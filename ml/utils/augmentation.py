"""
augmentation.py
---------------
Reusable augmentation pipelines for training and inference preprocessing.

Design goals:
- `get_train_augmentation()` — aggressive augmentation for training
- `get_val_augmentation()`   — deterministic resize/normalize only
- `get_inference_preprocess()` — same as val; used in the API server
"""

import tensorflow as tf


# ---------------------------------------------------------------------------
# Image size expected by MobileNetV2 and EfficientNetB0
# ---------------------------------------------------------------------------
IMAGE_SIZE = (224, 224)


# ---------------------------------------------------------------------------
# Training Augmentation
# Applied only during training to improve generalisation.
# Simulates real-world field conditions: varying light, angles, partial views.
# ---------------------------------------------------------------------------
def get_train_augmentation():
    """
    Returns a tf.keras.Sequential model that applies random augmentations
    to a batch of images in the range [0, 255] (uint8 or float).
    """
    return tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal_and_vertical"),
        tf.keras.layers.RandomRotation(0.20),            # ±20% rotation
        tf.keras.layers.RandomZoom(0.15),                # ±15% zoom
        tf.keras.layers.RandomBrightness(0.25),          # ±25% brightness
        tf.keras.layers.RandomContrast(0.20),            # ±20% contrast
        tf.keras.layers.RandomTranslation(0.10, 0.10),   # ±10% shift
    ], name="train_augmentation")


# ---------------------------------------------------------------------------
# Validation / Test Augmentation
# No random ops — consistent preprocessing for reproducible evaluation.
# ---------------------------------------------------------------------------
def get_val_augmentation():
    """
    Returns a tf.keras.Sequential model that only resizes images.
    Normalisation is applied inside the model backbone (preprocessing_input).
    """
    return tf.keras.Sequential([
        # No random transforms — validation must be deterministic
    ], name="val_augmentation")


# ---------------------------------------------------------------------------
# Inference Preprocessing (used by the API server)
# Converts a raw PIL image to a normalised numpy tensor.
# ---------------------------------------------------------------------------
def preprocess_for_inference(pil_image, model_type: str = "mobilenet") -> "np.ndarray":
    """
    Converts a PIL image to a model-ready numpy array.

    Args:
        pil_image : PIL.Image — the raw image from upload.
        model_type: 'mobilenet' or 'efficientnet' — determines normalisation.

    Returns:
        np.ndarray of shape (1, 224, 224, 3) ready for model.predict().
    """
    import numpy as np
    from PIL import Image

    # Resize to model input size
    img = pil_image.convert("RGB").resize(IMAGE_SIZE, Image.BILINEAR)
    arr = np.array(img, dtype=np.float32)  # shape: (224, 224, 3)

    # Apply backbone-specific normalisation
    if model_type == "efficientnet":
        from tensorflow.keras.applications.efficientnet import preprocess_input
    else:
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

    arr = preprocess_input(arr)             # scales to [-1, 1] for MobileNet
    return np.expand_dims(arr, axis=0)      # shape: (1, 224, 224, 3)
