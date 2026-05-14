"""
retrieve.py
-----------
Retrieves relevant knowledge from the ChromaDB vector store and generates
structured farmer advice using either an LLM (OpenAI) or a template fallback.

The function get_rag_suggestion() is the public API called by the FastAPI route.
"""

import json
import os
import re
import logging
from pathlib import Path

from dotenv import load_dotenv

from .ingest import load_vector_store
from .prompts import get_prompt

# Load environment variables
BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")

logger = logging.getLogger(__name__)

# Cache the vector store so it's not reloaded on every request
_vector_store = None


def _get_vector_store():
    """Lazy-load and cache the vector store."""
    global _vector_store
    if _vector_store is None:
        _vector_store = load_vector_store()
    return _vector_store


def get_rag_suggestion(
    crop: str,
    disease: str,
    location: str,
    farmer_level: str = "beginner",
) -> dict:
    """
    Retrieves relevant knowledge base chunks and generates structured advice.

    Args:
        crop: Crop name (e.g., "Rice")
        disease: Disease name (e.g., "Blast")
        location: Region (e.g., "Bihar")
        farmer_level: "beginner" or "expert"

    Returns:
        {
            "suggestion": str,
            "precautions": list[str],
            "treatment": list[str],
            "confidence": float,
            "sources": list[str]
        }
    """
    vs = _get_vector_store()

    if vs is None:
        logger.warning("Vector store not available. Returning fallback response.")
        return _fallback_response(crop, disease, location)

    # ── Retrieve top-3 relevant chunks ────────────────────────────────────────
    query = f"{disease} in {crop} treatment prevention precautions {location}"
    try:
        results = vs.similarity_search_with_relevance_scores(query, k=3)
    except Exception as e:
        logger.error(f"Vector search failed: {e}")
        return _fallback_response(crop, disease, location)

    if not results:
        logger.warning(f"No results found for query: {query}")
        return _fallback_response(crop, disease, location)

    # Extract context and source filenames
    context_parts = []
    sources = set()
    avg_score = 0.0

    for doc, score in results:
        context_parts.append(doc.page_content)
        source_file = Path(doc.metadata.get("source", "unknown")).name
        sources.add(source_file)
        avg_score += score

    context = "\n\n---\n\n".join(context_parts)
    avg_score = avg_score / len(results) if results else 0.0

    # ── Generate advice ────────────────────────────────────────────────────────
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if openai_key:
        advice = _generate_with_llm(context, crop, disease, location, farmer_level, openai_key)
    else:
        advice = _generate_from_template(context, crop, disease, location, farmer_level)

    advice["confidence"] = round(avg_score, 2)
    advice["sources"] = sorted(sources)

    return advice


# ---------------------------------------------------------------------------
# LLM-based generation (OpenAI)
# ---------------------------------------------------------------------------

def _generate_with_llm(
    context: str,
    crop: str,
    disease: str,
    location: str,
    farmer_level: str,
    api_key: str,
) -> dict:
    """Uses OpenAI GPT-3.5-turbo to generate advice from retrieved context."""
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        prompt_template = get_prompt(farmer_level)
        prompt = prompt_template.format(
            context=context,
            disease=disease,
            crop=crop,
            location=location,
        )

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an agricultural expert. Respond only in valid JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=800,
        )

        content = response.choices[0].message.content.strip()

        # Try to parse JSON from the response
        try:
            advice = json.loads(content)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                advice = json.loads(json_match.group())
            else:
                logger.warning("LLM returned non-JSON response. Falling back to template.")
                return _generate_from_template(context, crop, disease, location, farmer_level)

        # Ensure required keys exist
        return {
            "suggestion": advice.get("suggestion", ""),
            "precautions": advice.get("precautions", []),
            "treatment": advice.get("treatment", []),
        }

    except Exception as e:
        logger.error(f"LLM generation failed: {e}. Using template fallback.")
        return _generate_from_template(context, crop, disease, location, farmer_level)


# ---------------------------------------------------------------------------
# Template-based fallback (no LLM required)
# ---------------------------------------------------------------------------

def _generate_from_template(
    context: str,
    crop: str,
    disease: str,
    location: str,
    farmer_level: str,
) -> dict:
    """
    Extracts structured advice directly from retrieved document chunks
    without requiring an LLM. Works fully offline.
    """
    precautions = _extract_section(context, "Precautions")
    treatment = _extract_section(context, "Treatment")
    prevention = _extract_section(context, "Prevention")
    symptoms = _extract_section(context, "Symptoms")

    # Build suggestion from available info
    if farmer_level == "beginner":
        suggestion = (
            f"Aapke {crop} mein {disease} ki bimari lag sakti hai. "
            f"{location} area mein yeh common hai. "
        )
        if treatment:
            suggestion += f"Sabse pehle {treatment[0].lower()} karein. "
        if precautions:
            suggestion += f"Dhyan rakhein: {precautions[0].lower()}"
    else:
        suggestion = (
            f"{disease} has been identified in {crop} cultivation in the {location} region. "
        )
        if symptoms:
            suggestion += f"Key symptoms include: {symptoms[0]}. "
        if treatment:
            suggestion += f"Primary treatment: {treatment[0]}. "
        if prevention:
            suggestion += f"Preventive measure: {prevention[0]}"

    return {
        "suggestion": suggestion.strip(),
        "precautions": precautions[:3] if precautions else [
            f"Monitor your {crop} field regularly for {disease} symptoms",
            "Consult your local Krishi Vigyan Kendra (KVK) for expert advice",
            "Avoid using untested chemicals or remedies",
        ],
        "treatment": treatment[:3] if treatment else [
            f"Contact your nearest agriculture office for {disease} treatment options",
            f"Use disease-resistant {crop} varieties for next season",
        ],
    }


def _extract_section(text: str, section_name: str) -> list:
    """
    Extracts bullet points from a named section in the document text.
    Looks for patterns like:
        Treatment:
        - item 1
        - item 2
    """
    lines = text.split("\n")
    items = []
    in_section = False

    for line in lines:
        stripped = line.strip()

        # Check if this is the start of our target section
        if stripped.lower().startswith(section_name.lower()):
            in_section = True
            continue

        # If we're in the section, collect bullet points
        if in_section:
            if stripped.startswith("- "):
                items.append(stripped[2:].strip())
            elif stripped and not stripped.startswith("-") and ":" in stripped:
                # Hit the next section header
                break
            elif not stripped:
                # Empty line might end section, but only if we already have items
                if items:
                    break

    return items


# ---------------------------------------------------------------------------
# Emergency fallback
# ---------------------------------------------------------------------------

def _fallback_response(crop: str, disease: str, location: str) -> dict:
    """Last-resort response when vector store is unavailable."""
    return {
        "suggestion": (
            f"Aapke {crop} mein {disease} ka anumaaan hai. "
            f"Apne nearest Krishi Vigyan Kendra (KVK) ya agriculture office se turant sampark karein. "
            f"Woh aapko {location} ke liye sahi salah de sakte hain."
        ),
        "precautions": [
            "Infected plants ko turant remove karein aur jala dein",
            "Baki healthy plants ko zyada paani na dein",
            "Apne kheti ke tools ko saaf karein before using on healthy crops",
        ],
        "treatment": [
            f"Local agriculture office se {disease} ke liye recommended dawai lein",
            f"Disease-resistant {crop} ki variety next season ke liye use karein",
        ],
        "confidence": 0.0,
        "sources": [],
    }
