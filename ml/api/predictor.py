"""
predictor.py
------------
Loads the trained model and runs inference on a PIL image.

Supports both .h5 (full Keras) and .tflite (quantised mobile model).
The API server uses TFLite by default for faster inference.
"""

import sys
from pathlib import Path
from typing import Optional

import numpy as np

ROOT = Path(__file__).resolve().parent.parent          # ml/
sys.path.insert(0, str(ROOT))
from utils.augmentation import preprocess_for_inference
from utils.label_map import load_class_names

MODELS_DIR = ROOT / "models"
DATA_DIR   = ROOT / "data"


class CropPredictor:
    """
    Singleton-friendly predictor that loads the model once and provides
    a `predict()` method for repeated inference calls.
    """

    def __init__(self, use_tflite: bool = True):
        self.class_names = load_class_names(str(DATA_DIR))
        self.use_tflite  = use_tflite

        if use_tflite:
            self._load_tflite()
        else:
            self._load_keras()

    # ── TFLite path (production default) ────────────────────────────────────
    def _load_tflite(self):
        try:
            # Python 3.13+: use ai-edge-litert (official tflite-runtime successor)
            from ai_edge_litert.interpreter import Interpreter
        except ImportError:
            try:
                from tflite_runtime.interpreter import Interpreter
            except ImportError:
                # Fallback to full tensorflow
                import tensorflow as tf
                Interpreter = tf.lite.Interpreter
        tflite_path = MODELS_DIR / "crop_model.tflite"
        if not tflite_path.exists():
            raise FileNotFoundError(
                f"TFLite model not found at {tflite_path}. "
                "Run 'python training/train.py' first."
            )
        self.interpreter = Interpreter(model_path=str(tflite_path))
        self.interpreter.allocate_tensors()
        self.input_details  = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        print(f"[Predictor] ✅ TFLite model loaded: {tflite_path}")

    # ── Full Keras path (dev / accuracy testing) ─────────────────────────────
    def _load_keras(self):
        import tensorflow as tf
        keras_path = MODELS_DIR / "crop_model.h5"
        if not keras_path.exists():
            raise FileNotFoundError(
                f"Keras model not found at {keras_path}."
            )
        self.keras_model = tf.keras.models.load_model(str(keras_path))
        print(f"[Predictor] ✅ Keras model loaded: {keras_path}")

    # ── Inference ────────────────────────────────────────────────────────────
    def predict(self, pil_image) -> dict:
        """
        Runs inference and returns a structured prediction dict.

        Args:
            pil_image: PIL.Image object

        Returns:
            {
                "class_index": int,
                "class_name":  str,
                "confidence":  float,          # 0.0 – 1.0
                "all_scores":  list[float],
            }
        """
        tensor = preprocess_for_inference(pil_image).astype(np.float32)

        if self.use_tflite:
            probs = self._run_tflite(tensor)
        else:
            probs = self._run_keras(tensor)

        idx        = int(np.argmax(probs))
        confidence = float(probs[idx])
        name       = self.class_names[idx] if idx < len(self.class_names) else "Unknown"

        return {
            "class_index": idx,
            "class_name":  name,
            "confidence":  round(confidence, 4),
            "all_scores":  [round(float(p), 4) for p in probs],
        }

    def _run_tflite(self, tensor: np.ndarray) -> np.ndarray:
        self.interpreter.set_tensor(self.input_details[0]["index"], tensor)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]["index"])
        return output[0]   # squeeze batch dimension

    def _run_keras(self, tensor: np.ndarray) -> np.ndarray:
        output = self.keras_model.predict(tensor, verbose=0)
        return output[0]
