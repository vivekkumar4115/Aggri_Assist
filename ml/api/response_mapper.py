"""
response_mapper.py
------------------
Converts the raw predictor output dict into the exact JSON structure
expected by the React Native app's CropScannerScreen.

App schema (DO NOT CHANGE):
{
  "crop":    { "name", "scientificName", "confidence" },
  "health":  { "status", "confidence" },
  "disease": { "name", "severity", "affectedArea" },
  "recommendations": []
}
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from utils.label_map import (
    CROP_SCIENTIFIC_NAMES,
    get_recommendations,
    get_disease_meta,
    is_healthy,
)

# Minimum confidence to accept a prediction. Below this we return
# a low-confidence response instead of a potentially wrong diagnosis.
CONFIDENCE_THRESHOLD = 0.40


def map_to_app_response(prediction: dict) -> dict:
    """
    Maps the raw predictor output to the React Native app JSON schema.

    Args:
        prediction: Output from CropPredictor.predict()

    Returns:
        dict matching the app's expected JSON structure exactly.
    """
    class_name = prediction["class_name"]   # e.g. "Leaf_Blast"
    confidence = prediction["confidence"]   # 0.0 – 1.0

    # ── Low confidence guard ─────────────────────────────────────────────────
    if confidence < CONFIDENCE_THRESHOLD:
        return _low_confidence_response(confidence)

    # ── Determine if healthy or diseased ─────────────────────────────────────
    healthy = is_healthy(class_name)

    # ── Crop field ────────────────────────────────────────────────────────────
    # This dataset is rice-only; in future multi-crop models, the crop name
    # would be a separate model output. For now it's always rice.
    crop_name = "Rice"
    scientific = CROP_SCIENTIFIC_NAMES.get(crop_name.lower(), "Oryza sativa")

    crop_block = {
        "name":           crop_name,
        "scientificName": scientific,
        "confidence":     round(confidence * 100),   # UI shows as integer %
    }

    # ── Health field ──────────────────────────────────────────────────────────
    if healthy:
        health_status = "healthy"
    elif confidence >= 0.75:
        health_status = "diseased"
    else:
        health_status = "stressed"

    health_block = {
        "status":     health_status,
        "confidence": round(confidence * 100),
    }

    # ── Disease field ─────────────────────────────────────────────────────────
    if healthy:
        disease_block = {
            "name":         "None",
            "severity":     "None",
            "affectedArea": "0%",
            "image":        "🌿",
        }
    else:
        meta = get_disease_meta(class_name)
        readable_name = class_name.replace("_", " ").title()
        disease_block = {
            "name":         readable_name,
            "severity":     meta["severity"],
            "affectedArea": meta["affectedArea"],
            "image":        "🍂",
        }

    # ── Recommendations ───────────────────────────────────────────────────────
    recommendations = get_recommendations(class_name)

    return {
        "crop":            crop_block,
        "health":          health_block,
        "disease":         disease_block,
        "recommendations": recommendations,
    }


def _low_confidence_response(confidence: float) -> dict:
    """Returned when the model is not confident enough to give a diagnosis."""
    return {
        "crop": {
            "name":           "Unknown",
            "scientificName": "",
            "confidence":     round(confidence * 100),
        },
        "health": {
            "status":     "stressed",
            "confidence": round(confidence * 100),
        },
        "disease": {
            "name":         "Inconclusive",
            "severity":     "Unknown",
            "affectedArea": "Unknown",
            "image":        "❓",
        },
        "recommendations": [
            {
                "id": 1,
                "type": "preventive",
                "title": "Retake Photo",
                "description": (
                    "The image quality or angle was insufficient for a reliable diagnosis. "
                    "Please retake a close-up, well-lit photo of the affected leaf."
                ),
                "urgent": True,
            },
            {
                "id": 2,
                "type": "preventive",
                "title": "Consult an Expert",
                "description": "If the problem persists, contact your local agricultural extension officer.",
                "urgent": False,
            },
        ],
    }
