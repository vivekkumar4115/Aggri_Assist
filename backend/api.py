"""
api.py
------
FastAPI route definitions for the AgriAssist backend.

Endpoints:
    POST /detect-disease   — CNN-based crop disease detection
    POST /rag-suggestion   — RAG-powered treatment advisory
    GET  /health           — Health check
"""

import io
import os
import logging
import requests

from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from pydantic import BaseModel, Field

from .ml.predict import predict_disease, is_model_loaded
from .rag.retrieve import get_rag_suggestion, _get_vector_store

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# Request/Response models
# ---------------------------------------------------------------------------

class RagRequest(BaseModel):
    crop: str = Field(..., example="Rice")
    disease: str = Field(..., example="Blast")
    location: str = Field("India", example="Bihar")
    farmer_level: str = Field("beginner", example="beginner")


class RagResponse(BaseModel):
    suggestion: str
    precautions: list[str]
    treatment: list[str]
    confidence: float
    sources: list[str]


class DiseaseResponse(BaseModel):
    disease: str
    confidence: float
    crop: str


class HealthResponse(BaseModel):
    status: str
    rag: str
    model: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    vs = _get_vector_store()
    return {
        "status": "ok",
        "rag": "ready" if vs is not None else "not_initialized",
        "model": "loaded" if is_model_loaded() else "mock_mode",
    }


@router.post("/detect-disease", response_model=DiseaseResponse)
async def detect_disease(
    image: UploadFile = File(...),
    crop: str = Form("Rice"),
):
    """
    Accepts an uploaded crop image and returns disease prediction.

    - **image**: JPEG/PNG image of the affected crop leaf
    - **crop**: Crop type (Rice, Wheat, Tomato, etc.)
    """
    # Validate file type
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail=f"Uploaded file is not an image. Got: {image.content_type}",
        )

    try:
        image_bytes = await image.read()
    except Exception as e:
        logger.error(f"Failed to read uploaded image: {e}")
        raise HTTPException(status_code=500, detail="Failed to read image file.")

    result = predict_disease(image_bytes, crop)
    logger.info(f"Disease detection: {result['disease']} ({result['confidence']:.2%})")
    return result


@router.post("/rag-suggestion", response_model=RagResponse)
async def rag_suggestion(request: RagRequest):
    """
    Returns RAG-powered treatment advice for a detected crop disease.

    - **crop**: Crop name (e.g., "Rice")
    - **disease**: Disease name (e.g., "Blast")
    - **location**: Region (e.g., "Bihar")
    - **farmer_level**: "beginner" for Hinglish, "expert" for technical language
    """
    result = get_rag_suggestion(
        crop=request.crop,
        disease=request.disease,
        location=request.location,
        farmer_level=request.farmer_level,
    )
    logger.info(
        f"RAG suggestion for {request.disease}/{request.crop}: "
        f"{len(result.get('sources', []))} sources, "
        f"confidence={result.get('confidence', 0):.2f}"
    )
    return result


@router.get("/weather")
async def get_weather(lat: float = None, lon: float = None, q: str = None):
    """
    Proxies to OpenWeather API for current weather data.
    Supports coordinates (lat, lon) or city name (q).
    """
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        return {
            "temperature": 32, "condition": "Partly Cloudy", "humidity": 65,
            "wind_speed": 12, "location": "Mumbai (Mock)", "mock": True
        }

    try:
        # If city name is provided, get coordinates first
        if q and not (lat and lon):
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={q}&limit=1&appid={api_key}"
            geo_res = requests.get(geo_url).json()
            if geo_res:
                lat, lon = geo_res[0]["lat"], geo_res[0]["lon"]
            else:
                raise HTTPException(status_code=404, detail="City not found")
        
        # Default to Mumbai if nothing provided
        if lat is None or lon is None:
            lat, lon = 19.0760, 72.8777

        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return {
            "temperature": round(data["main"]["temp"]),
            "condition": data["weather"][0]["main"],
            "humidity": data["main"]["humidity"],
            "wind_speed": round(data["wind"]["speed"] * 3.6),
            "location": data["name"],
            "lat": lat,
            "lon": lon,
            "mock": False
        }
    except Exception as e:
        logger.error(f"Weather API error: {e}")
        return {
            "temperature": 32, "condition": "Error", "humidity": 0,
            "wind_speed": 0, "location": "Error", "mock": True
        }
