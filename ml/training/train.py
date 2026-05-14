"""
train.py
--------
End-to-end training pipeline for crop disease detection.

Strategy:
  Phase 1 — Train only the classifier head (backbone frozen)
  Phase 2 — Fine-tune the last N backbone layers with a low learning rate

Supported backbones: MobileNetV2 (fast) | EfficientNetB0 (accurate)

Run:
    python training/train.py                        # default MobileNetV2
    python training/train.py --backbone efficientnet
"""

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau,
    TensorBoard,
)

# ---------------------------------------------------------------------------
# Resolve paths regardless of where the script is run from
# ---------------------------------------------------------------------------
ROOT       = Path(__file__).resolve().parent.parent          # ml/
DATA_DIR   = ROOT / "data"
MODELS_DIR = ROOT / "models"
LOGS_DIR   = ROOT / "logs"
UTILS_DIR  = ROOT / "utils"

sys.path.insert(0, str(ROOT))
from utils.augmentation import IMAGE_SIZE, get_train_augmentation
from utils.label_map import load_class_names

MODELS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Hyperparameters
# ---------------------------------------------------------------------------
BATCH_SIZE       = 32
EPOCHS_HEAD      = 20     # Phase 1: head only
EPOCHS_FINETUNE  = 30     # Phase 2: fine-tune
FINETUNE_LR      = 1e-5   # low LR for fine-tuning to avoid forgetting
HEAD_LR          = 1e-3
DROPOUT_RATE     = 0.3
FINETUNE_LAYERS  = 30     # number of layers to unfreeze from the backbone top


# ---------------------------------------------------------------------------
# Step 1 — Build tf.data pipelines
# ---------------------------------------------------------------------------
def build_datasets(backbone_name: str):
    """
    Builds train, validation, and test tf.data.Dataset objects using
    image_dataset_from_directory (Memory-efficient; no full load into RAM).
    """
    # Backbone-specific preprocessing (applied inside the model graph)
    if backbone_name == "efficientnet":
        preprocess_fn = tf.keras.applications.efficientnet.preprocess_input
    else:
        preprocess_fn = tf.keras.applications.mobilenet_v2.preprocess_input

    common_kwargs = dict(
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
        shuffle=True,
        seed=42,
    )

    train_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR / "train", **common_kwargs
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR / "validation", **common_kwargs
    )
    test_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR / "test", **common_kwargs
    )

    # Save class names in the order Keras uses them (alphabetical by default)
    class_names = train_ds.class_names
    (DATA_DIR / "class_names.txt").write_text("\n".join(class_names))
    print(f"[Data] Classes ({len(class_names)}): {class_names}")

    # Apply augmentation and normalisation
    augment = get_train_augmentation()

    def augment_and_normalize(images, labels):
        images = augment(images, training=True)
        images = preprocess_fn(images)
        return images, labels

    def normalize_only(images, labels):
        return preprocess_fn(images), labels

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = (
        train_ds
        .map(augment_and_normalize, num_parallel_calls=AUTOTUNE)
        .prefetch(AUTOTUNE)
    )
    val_ds  = val_ds.map(normalize_only, num_parallel_calls=AUTOTUNE).prefetch(AUTOTUNE)
    test_ds = test_ds.map(normalize_only, num_parallel_calls=AUTOTUNE).prefetch(AUTOTUNE)

    # Handle class imbalance via sample weights
    # Count images per class in train split
    counts = np.zeros(len(class_names))
    for label_folder in (DATA_DIR / "train").iterdir():
        if label_folder.is_dir() and label_folder.name in class_names:
            idx = class_names.index(label_folder.name)
            counts[idx] = sum(1 for _ in label_folder.iterdir())

    total = counts.sum()
    class_weights = {
        i: (total / (len(class_names) * cnt)) if cnt > 0 else 1.0
        for i, cnt in enumerate(counts)
    }
    print(f"[Data] Class weights: {class_weights}")

    return train_ds, val_ds, test_ds, class_names, class_weights


# ---------------------------------------------------------------------------
# Step 2 — Build model
# ---------------------------------------------------------------------------
def build_model(backbone_name: str, num_classes: int) -> Model:
    """
    Builds a transfer-learning model with a frozen backbone and a custom head.
    """
    input_shape = IMAGE_SIZE + (3,)

    if backbone_name == "efficientnet":
        backbone = tf.keras.applications.EfficientNetB0(
            include_top=False,
            weights="imagenet",
            input_shape=input_shape,
        )
        print("[Model] Backbone: EfficientNetB0")
    else:
        backbone = tf.keras.applications.MobileNetV2(
            include_top=False,
            weights="imagenet",
            input_shape=input_shape,
        )
        print("[Model] Backbone: MobileNetV2")

    # Phase 1: freeze entire backbone
    backbone.trainable = False

    # Classifier head
    inputs  = tf.keras.Input(shape=input_shape)
    x = backbone(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(DROPOUT_RATE)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = Model(inputs, outputs)
    model.summary()
    return model, backbone


# ---------------------------------------------------------------------------
# Step 3 — Phase 1: Train head
# ---------------------------------------------------------------------------
def train_head(model, backbone, train_ds, val_ds, class_weights, backbone_name):
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=HEAD_LR),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        EarlyStopping(
            monitor="val_accuracy",
            patience=5,
            restore_best_weights=True,
            verbose=1,
        ),
        ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1,
        ),
        ModelCheckpoint(
            filepath=str(MODELS_DIR / f"best_head_{backbone_name}.keras"),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1,
        ),
        TensorBoard(log_dir=str(LOGS_DIR / "head")),
    ]

    print("\n[Phase 1] Training classifier head...")
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS_HEAD,
        callbacks=callbacks,
        class_weight=class_weights,
        verbose=1,
    )
    return history


# ---------------------------------------------------------------------------
# Step 4 — Phase 2: Fine-tune top backbone layers
# ---------------------------------------------------------------------------
def fine_tune(model, backbone, train_ds, val_ds, class_weights, backbone_name):
    # Unfreeze the last FINETUNE_LAYERS layers of the backbone
    backbone.trainable = True
    for layer in backbone.layers[:-FINETUNE_LAYERS]:
        layer.trainable = False

    trainable_count = sum(1 for l in backbone.layers if l.trainable)
    print(f"[Phase 2] Fine-tuning top {trainable_count} backbone layers...")

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=FINETUNE_LR),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        EarlyStopping(
            monitor="val_accuracy",
            patience=7,
            restore_best_weights=True,
            verbose=1,
        ),
        ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.3,
            patience=4,
            min_lr=1e-8,
            verbose=1,
        ),
        ModelCheckpoint(
            filepath=str(MODELS_DIR / "crop_model.keras"),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1,
        ),
        TensorBoard(log_dir=str(LOGS_DIR / "finetune")),
    ]

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS_FINETUNE,
        callbacks=callbacks,
        class_weight=class_weights,
        verbose=1,
    )
    return history


# ---------------------------------------------------------------------------
# Step 5 — Evaluate on test set
# ---------------------------------------------------------------------------
def evaluate(model, test_ds):
    print("\n[Evaluate] Running test set evaluation...")
    loss, acc = model.evaluate(test_ds, verbose=1)
    print(f"[Evaluate] Test accuracy: {acc*100:.2f}%  |  Loss: {loss:.4f}")
    return acc


# ---------------------------------------------------------------------------
# Step 6 — Export to .h5 and .tflite
# ---------------------------------------------------------------------------
def export_models(model, backbone_name: str):
    # Save as HDF5 for full Keras usage
    h5_path = MODELS_DIR / "crop_model.h5"
    model.save(str(h5_path))
    print(f"[Export] Saved .h5 → {h5_path}")

    # Convert to TFLite for mobile deployment
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]   # int8 quantisation
    tflite_model = converter.convert()

    tflite_path = MODELS_DIR / "crop_model.tflite"
    tflite_path.write_bytes(tflite_model)
    print(f"[Export] Saved .tflite → {tflite_path}")
    print(f"[Export] TFLite model size: {tflite_path.stat().st_size / 1024:.1f} KB")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--backbone",
        choices=["mobilenet", "efficientnet"],
        default="mobilenet",
        help="Backbone architecture (default: mobilenet)",
    )
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  Crop Disease Detection — Training Pipeline")
    print(f"  Backbone: {args.backbone}")
    print(f"{'='*60}\n")

    # GPU memory growth (prevents OOM on smaller GPUs)
    for gpu in tf.config.list_physical_devices("GPU"):
        tf.config.experimental.set_memory_growth(gpu, True)

    # Build data pipelines
    train_ds, val_ds, test_ds, class_names, class_weights = build_datasets(args.backbone)
    num_classes = len(class_names)

    # Build model
    model, backbone = build_model(args.backbone, num_classes)

    # Phase 1: Train head
    train_head(model, backbone, train_ds, val_ds, class_weights, args.backbone)

    # Phase 2: Fine-tune
    fine_tune(model, backbone, train_ds, val_ds, class_weights, args.backbone)

    # Evaluate
    acc = evaluate(model, test_ds)
    if acc < 0.90:
        print(f"[Warning] Accuracy below 90% ({acc*100:.1f}%). Consider more data or epochs.")

    # Export
    export_models(model, args.backbone)

    print("\n[Done] Training complete. Models saved to ml/models/")


if __name__ == "__main__":
    main()
