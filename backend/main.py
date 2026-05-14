"""
main.py
-------
FastAPI application entry point for the AgriAssist backend.
Mounts routes from api.py and initializes the ML model + RAG vector store at startup.

Start:
    uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
"""

import logging
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load .env before any other imports that need env vars
BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")

from .api import router
from .ml.predict import _load_model, is_model_loaded
from .rag.ingest import load_vector_store

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AgriAssist — Crop Disease Detection & RAG Advisory API",
    description=(
        "Upload a crop image for AI-powered disease diagnosis, "
        "then get personalized treatment advice powered by RAG."
    ),
    version="2.0.0",
)

# Allow React Native app calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routes
app.include_router(router)


# ---------------------------------------------------------------------------
# Startup: load model and vector store
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def on_startup():
    logger.info("=" * 60)
    logger.info("  AgriAssist Backend — Starting Up")
    logger.info("=" * 60)

    # Load CNN model
    logger.info("Loading CNN disease detection model...")
    model_ok = _load_model()
    if model_ok:
        logger.info("[OK] CNN model loaded.")
    else:
        logger.warning("[!] CNN model not found. Running in MOCK mode.")

    # Load RAG vector store
    logger.info("Loading RAG vector store...")
    from .rag.retrieve import _get_vector_store
    vs = _get_vector_store()
    if vs:
        logger.info("[OK] RAG vector store loaded.")
    else:
        logger.warning(
            "[!] RAG vector store not found. "
            "Run 'python -m backend.rag.ingest' to build it."
        )

    logger.info("=" * 60)
    logger.info(f"  Model: {'loaded' if is_model_loaded() else 'mock_mode'}")
    from .rag.retrieve import _get_vector_store
    vs = _get_vector_store()
    logger.info(f"  RAG:   {'ready' if vs else 'not_initialized'}")
    logger.info("=" * 60)


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "app": "AgriAssist Backend",
        "version": "2.0.0",
        "endpoints": {
            "detect_disease": "POST /detect-disease",
            "rag_suggestion": "POST /rag-suggestion",
            "health": "GET /health",
            "docs": "GET /docs",
        },
    }
