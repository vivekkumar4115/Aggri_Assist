"""
predict.py
----------
CNN model inference for crop disease detection.
Supports loading a TFLite model from the existing ml/models/ directory,
or falls back to a mock predictor for demo purposes.

Usage:
    from backend.ml.predict import predict_disease
    result = predict_disease(image_bytes, crop="Rice")
"""

import io
import os
import logging
from pathlib import Path

import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent   # d:\Project\abc
ML_MODEL_PATH = os.environ.get(
    "ML_MODEL_PATH",
    str(PROJECT_ROOT / "ml" / "models" / "crop_model.tflite"),
)

# ---------------------------------------------------------------------------
# Model loading (lazy singleton)
# ---------------------------------------------------------------------------
_interpreter = None
_input_details = None
_output_details = None
_class_names = None
_model_loaded = False


def _load_model():
    """Attempts to load the TFLite model. Returns True if successful."""
    global _interpreter, _input_details, _output_details, _class_names, _model_loaded

    model_path = Path(ML_MODEL_PATH)
    if not model_path.exists():
        logger.warning(f"Model not found at {model_path}. Using mock predictor.")
        _model_loaded = False
        return False

    try:
        # Try ai_edge_litert first (Python 3.13+), then tflite_runtime, then tensorflow
        try:
            from ai_edge_litert.interpreter import Interpreter
        except ImportError:
            try:
                from tflite_runtime.interpreter import Interpreter
            except ImportError:
                import tensorflow as tf
                Interpreter = tf.lite.Interpreter

        _interpreter = Interpreter(model_path=str(model_path))
        _interpreter.allocate_tensors()
        _input_details = _interpreter.get_input_details()
        _output_details = _interpreter.get_output_details()

        # Load class names
        class_names_path = PROJECT_ROOT / "ml" / "data" / "class_names.txt"
        if class_names_path.exists():
            _class_names = class_names_path.read_text().strip().split("\n")
        else:
            _class_names = None

        _model_loaded = True
        logger.info(f"[OK] CNN model loaded: {model_path}")
        return True

    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        _model_loaded = False
        return False


def is_model_loaded() -> bool:
    """Returns True if the CNN model is ready for inference."""
    return _model_loaded


def predict_disease(image_bytes: bytes, crop: str = "Rice") -> dict:
    """
    Runs disease detection on an image.

    Args:
        image_bytes: Raw image file bytes (JPEG/PNG).
        crop: The crop type (used for context in mock mode).

    Returns:
        { "disease": str, "confidence": float, "crop": str }
    """
    global _model_loaded

    # Try loading model on first call
    if not _model_loaded and _interpreter is None:
        _load_model()

    if not _model_loaded:
        return _mock_predict(crop)

    return _real_predict(image_bytes, crop)


def _real_predict(image_bytes: bytes, crop: str) -> dict:
    """Runs actual TFLite inference."""
    try:
        # Decode and preprocess image
        pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # Get expected input shape from model
        input_shape = _input_details[0]["shape"]  # e.g., [1, 224, 224, 3]
        height, width = input_shape[1], input_shape[2]

        # Resize and normalize
        pil_image = pil_image.resize((width, height))
        img_array = np.array(pil_image, dtype=np.float32)
        img_array = np.expand_dims(img_array, axis=0)

        # Normalize to [-1, 1] range (MobileNetV2 preprocessing)
        img_array = (img_array / 127.5) - 1.0

        # Run inference
        _interpreter.set_tensor(_input_details[0]["index"], img_array)
        _interpreter.invoke()
        output = _interpreter.get_tensor(_output_details[0]["index"])

        probs = output[0]
        idx = int(np.argmax(probs))
        confidence = float(probs[idx])

        if _class_names and idx < len(_class_names):
            disease_name = _class_names[idx].replace("_", " ").title()
        else:
            disease_name = f"Class {idx}"

        return {
            "disease": disease_name,
            "confidence": round(confidence, 4),
            "crop": crop,
        }

    except Exception as e:
        logger.error(f"Inference error: {e}")
        return _mock_predict(crop)


# ---------------------------------------------------------------------------
# Mock predictor (demo mode when no model is available)
# ---------------------------------------------------------------------------

# Realistic mock predictions per crop type
_MOCK_PREDICTIONS = {
    "rice": [
        {"disease": "Rice Blast", "confidence": 0.92},
        {"disease": "Bacterial Blight", "confidence": 0.87},
        {"disease": "Brown Spot", "confidence": 0.78},
        {"disease": "Leaf Smut", "confidence": 0.81},
        {"disease": "Healthy", "confidence": 0.95},
    ],
    "wheat": [
        {"disease": "Wheat Rust", "confidence": 0.89},
        {"disease": "Loose Smut", "confidence": 0.84},
        {"disease": "Powdery Mildew", "confidence": 0.76},
        {"disease": "Healthy", "confidence": 0.93},
    ],
    "tomato": [
        {"disease": "Bacterial Spot", "confidence": 0.88},
        {"disease": "Leaf Curl Virus", "confidence": 0.91},
        {"disease": "Early Blight", "confidence": 0.82},
        {"disease": "Healthy", "confidence": 0.94},
    ],
}

_mock_counter = 0


def _mock_predict(crop: str) -> dict:
    """Returns a rotating mock prediction for the given crop."""
    global _mock_counter

    crop_key = crop.lower()
    predictions = _MOCK_PREDICTIONS.get(crop_key, _MOCK_PREDICTIONS["rice"])

    result = predictions[_mock_counter % len(predictions)]
    _mock_counter += 1

    logger.info(f"[Mock] Returning mock prediction: {result['disease']} ({result['confidence']})")

    return {
        "disease": result["disease"],
        "confidence": result["confidence"],
        "crop": crop,
    }
