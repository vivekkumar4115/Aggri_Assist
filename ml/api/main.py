"""
main.py
-------
FastAPI server exposing the crop disease detection API.

Endpoint:
  POST /analyze-crop
    - Accepts: multipart/form-data with an image file
    - Returns: JSON matching the React Native app schema

Start:
  uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

From the ml/ directory:
  uvicorn api.main:app --host 0.0.0.0 --port 8000
"""

import io
import sys
import time
import logging
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from api.predictor import CropPredictor
from api.response_mapper import map_to_app_response

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AgriAssist — Crop Disease Detection API",
    description="Upload a crop image to get AI-powered disease diagnosis and treatment recommendations.",
    version="1.0.0",
)

# Allow React Native app calls (enable all origins during development;
# restrict to your production domain before going live)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Load model at startup (once, not per request)
# ---------------------------------------------------------------------------
predictor: CropPredictor | None = None

@app.on_event("startup")
async def load_model():
    global predictor
    logger.info("Loading crop disease model...")
    try:
        predictor = CropPredictor(use_tflite=True)  # swap to False to use .h5
        logger.info("✅ Model loaded successfully.")
    except FileNotFoundError as e:
        logger.error(f"❌ {e}")
        logger.warning("Server will start but /analyze-crop will return 503 until model is available.")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "model_loaded": predictor is not None,
        "endpoints": {
            "analyze": "POST /analyze-crop",
            "docs": "/docs",
        },
    }


@app.get("/health")
async def health():
    return {"status": "ok", "model_loaded": predictor is not None}


@app.post("/analyze-crop")
async def analyze_crop(image: UploadFile = File(...)):
    """
    Analyzes a crop image and returns a disease diagnosis.

    - **image**: JPEG / PNG image file of the affected crop leaf.

    Returns the exact JSON structure expected by the React Native app.
    """

    # ── Guard: model not loaded ──────────────────────────────────────────────
    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Model is not loaded. Run training first and restart the server.",
        )

    # ── Guard: file must be an image ─────────────────────────────────────────
    if not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail=f"Uploaded file is not an image. Got: {image.content_type}",
        )

    # ── Read and decode image ────────────────────────────────────────────────
    try:
        raw_bytes = await image.read()
        pil_image = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    except UnidentifiedImageError:
        raise HTTPException(
            status_code=422,
            detail="Could not decode image file. Please upload a valid JPEG or PNG.",
        )
    except Exception as exc:
        logger.error(f"Image read error: {exc}")
        raise HTTPException(status_code=500, detail="Failed to process image.")

    # ── Run inference ─────────────────────────────────────────────────────────
    try:
        t0 = time.perf_counter()
        raw_prediction = predictor.predict(pil_image)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

        logger.info(
            f"Prediction: {raw_prediction['class_name']} "
            f"({raw_prediction['confidence']*100:.1f}%) in {elapsed_ms}ms"
        )
    except Exception as exc:
        logger.error(f"Inference error: {exc}")
        raise HTTPException(status_code=500, detail="Model inference failed.")

    # ── Map to app response schema ────────────────────────────────────────────
    try:
        app_response = map_to_app_response(raw_prediction)
    except Exception as exc:
        logger.error(f"Response mapping error: {exc}")
        raise HTTPException(status_code=500, detail="Failed to format response.")

    # ── Add inference metadata (not used by UI, useful for debugging) ─────────
    app_response["_meta"] = {
        "inference_ms": elapsed_ms,
        "raw_class": raw_prediction["class_name"],
        "raw_confidence": raw_prediction["confidence"],
    }

    return JSONResponse(content=app_response)
