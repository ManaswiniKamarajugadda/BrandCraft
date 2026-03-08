"""
brand_kit.py
Route for generating a strategic Brand Identity Kit.
Focuses on Personality, Tone, Colors, and Typography.
"""

import json
import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.groq_service import call_groq

router = APIRouter()

# ── Request / Response Schemas ────────────────────────────────────────────────

class BrandKitRequest(BaseModel):
    brand_name: str
    tone: str
    business_idea: str = ""
    industry: str = ""

class ToneGuideline(BaseModel):
    do: str
    dont: str

class ColorSwatch(BaseModel):
    hex: str
    name: str
    use_case: str

class VisualKit(BaseModel):
    colors: list[ColorSwatch]
    typography_header: str
    typography_body: str

class BrandKitResponse(BaseModel):
    mission_vision: str
    core_values: list[str]
    brand_personality: list[str]
    tone_guidelines: ToneGuideline
    visual_kit: VisualKit

# ── Route Handler ─────────────────────────────────────────────────────────────

@router.post("/generate-brand-kit", response_model=BrandKitResponse)
def generate_brand_kit_endpoint(request: BrandKitRequest):
    """
    Generate a Strategic Brand Identity Kit using AI.
    """
    system_prompt = (
        "You are an expert Brand Strategist and Identity Designer. "
        "Your goal is to define the soul and visual direction of a brand. "
        "Respond ONLY with a valid JSON object."
    )

    user_prompt = (
        f"Define the strategic identity for this business:\n"
        f"- Brand Name: {request.brand_name}\n"
        f"- Industry: {request.industry}\n"
        f"- Business Idea: {request.business_idea}\n"
        f"- Desired Tone: {request.tone}\n\n"
        f"The output must follow this JSON structure exactly:\n"
        f"{{\n"
        f"  \"mission_vision\": \"A deep, strategic mission/vision statement (60 words)\",\n"
        f"  \"core_values\": [\"Value 1\", \"Value 2\", \"Value 3\"],\n"
        f"  \"brand_personality\": [\"Trait 1\", \"Trait 2\", \"Trait 3\", \"Trait 4\"],\n"
        f"  \"tone_guidelines\": {{\n"
        f"    \"do\": \"Primary communication rule (e.g., Use active voice and warm metaphors)\",\n"
        f"    \"dont\": \"What to avoid (e.g., Avoid corporate jargon and clinical language)\"\n"
        f"  }},\n"
        f"  \"visual_kit\": {{\n"
        f"    \"colors\": [\n"
        f"      {{\"hex\": \"#HEX1\", \"name\": \"Color Name\", \"use_case\": \"Primary Brand Color\"}},\n"
        f"      {{\"hex\": \"#HEX2\", \"name\": \"Color Name\", \"use_case\": \"Secondary/Accent\"}},\n"
        f"      {{\"hex\": \"#HEX3\", \"name\": \"Color Name\", \"use_case\": \"Background/Neutral\"}}\n"
        f"    ],\n"
        f"    \"typography_header\": \"Suggested font for headers (e.g., Montserrat Bold)\",\n"
        f"    \"typography_body\": \"Suggested font for body text (e.g., Open Sans)\"\n"
        f"  }}\n"
        f"}}\n"
    )

    try:
        response_text = call_groq(prompt=user_prompt, system_message=system_prompt, temperature=0.7)
        
        # Clean response text
        clean = re.sub(r"```json|```", "", response_text).strip()
        data = json.loads(clean)
        return BrandKitResponse(**data)

    except Exception as e:
        print(f"Error in generate_brand_kit: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate brand kit: {str(e)}")
