"""
brand_name.py
Route for generating brand names, taglines, and brand descriptions
using the Groq LLM (LLaMA 3.1).
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.groq_service import call_groq

router = APIRouter()


# ── Request / Response Schemas ────────────────────────────────────────────────

class BrandNameRequest(BaseModel):
    business_idea: str          # What does the business do?
    industry: str               # e.g., "Tech", "Fashion", "Food"
    target_audience: str        # e.g., "Gen Z", "Small business owners"
    keywords: str               # Comma-separated keywords to include/inspire


class BrandNameResponse(BaseModel):
    brand_names: list[str]
    taglines: list[str]
    brand_description: str
    raw_response: str


# ── Route Handler ─────────────────────────────────────────────────────────────

@router.post("/generate-brand-name", response_model=BrandNameResponse)
def generate_brand_name(request: BrandNameRequest):
    """
    Generate 10 brand names, matching taglines, and a brand description
    based on the user's business concept.
    """
    # System instruction shapes the LLM's persona and output format
    system_message = """You are BrandCraft AI, a world-class branding strategist and creative director.
You create memorable, distinctive, and marketable brand names for startups and creators.
Always respond in valid JSON format only, with no extra text outside the JSON."""

    # Detailed prompt to guide the model's output
    prompt = f"""Generate branding assets for the following business:

Business Idea: {request.business_idea}
Industry: {request.industry}
Target Audience: {request.target_audience}
Keywords to inspire: {request.keywords}

Return ONLY a JSON object with this exact structure:
{{
  "brand_names": ["Name1", "Name2", "Name3", "Name4", "Name5", "Name6", "Name7", "Name8", "Name9", "Name10"],
  "taglines": ["Tagline for Name1", "Tagline for Name2", "Tagline for Name3", "Tagline for Name4", "Tagline for Name5", "Tagline for Name6", "Tagline for Name7", "Tagline for Name8", "Tagline for Name9", "Tagline for Name10"],
  "brand_description": "A 2-3 sentence compelling brand description that captures the essence, mission, and value proposition."
}}

Rules:
- Brand names should be creative, memorable, and easy to pronounce
- Mix different styles: compound words, invented words, acronyms, metaphors
- Taglines should be punchy, 5-8 words max
- Ensure names are unique and brandable (domain-friendly)"""

    try:
        raw = call_groq(prompt, system_message=system_message, temperature=0.9)

        # Parse JSON response from the LLM
        import json, re

        # Strip markdown code fences if present
        clean = re.sub(r"```json|```", "", raw).strip()
        data = json.loads(clean)

        return BrandNameResponse(
            brand_names=data.get("brand_names", []),
            taglines=data.get("taglines", []),
            brand_description=data.get("brand_description", ""),
            raw_response=raw
        )

    except json.JSONDecodeError:
        # If JSON parsing fails, return raw response and parse manually
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse LLM response as JSON. Raw: {raw[:300]}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))