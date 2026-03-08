"""
content_generator.py
Route for generating marketing content using Groq LLM (LLaMA 3.1).
Generates: brand story, slogan, Instagram caption, product description, and ad copy.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.groq_service import call_groq

router = APIRouter()


# ── Request / Response Schemas ────────────────────────────────────────────────

class ContentRequest(BaseModel):
    brand_name: str             # The brand name
    tagline: str = ""           # Optional tagline for context
    product_service: str        # What the brand sells or offers
    target_audience: str        # Who is the customer
    tone: str = "professional"  # e.g., "professional", "playful", "luxury", "bold"
    industry: str = ""          # Business category


class ContentResponse(BaseModel):
    brand_story: str
    marketing_slogan: str
    instagram_caption: str
    product_description: str
    ad_copy: str


# ── Route Handler ─────────────────────────────────────────────────────────────

@router.post("/generate-content", response_model=ContentResponse)
def generate_content(request: ContentRequest):
    """
    Generate a full suite of marketing content for a brand using Groq LLM.
    Returns brand story, slogan, Instagram caption, product description, and ad copy.
    """
    system_message = """You are BrandCraft AI, an elite copywriter and brand strategist.
You craft compelling marketing content that resonates with target audiences and drives engagement.
Always respond in valid JSON format only, with no extra text outside the JSON."""

    prompt = f"""Create comprehensive marketing content for this brand:

Brand Name: {request.brand_name}
Tagline: {request.tagline or "Not specified"}
Product/Service: {request.product_service}
Target Audience: {request.target_audience}
Brand Tone: {request.tone}
Industry: {request.industry or "Not specified"}

Return ONLY a JSON object with this exact structure:
{{
  "brand_story": "A compelling 3-4 paragraph brand origin story that emotionally connects with the audience. Include the why, the vision, and the impact.",
  "marketing_slogan": "A punchy, memorable slogan (5-8 words max) that captures the brand essence.",
  "instagram_caption": "An engaging Instagram post caption with relevant emojis, a hook, value proposition, call-to-action, and 5-8 hashtags.",
  "product_description": "A persuasive 2-3 paragraph product/service description highlighting features, benefits, and why it's superior. Use sensory language.",
  "ad_copy": "A compelling digital ad copy with: Headline (max 10 words), Subheadline (max 20 words), Body copy (2-3 sentences), and Call-to-action button text. (Format as a single string, NOT a nested object/dictionary)."
}}

Tone guidelines:
- professional: authoritative, trustworthy, corporate
- playful: fun, energetic, uses wordplay
- luxury: sophisticated, exclusive, aspirational
- bold: direct, confident, disruptive"""

    try:
        raw = call_groq(prompt, system_message=system_message, temperature=0.85)

        import json, re
        clean = re.sub(r"```json|```", "", raw).strip()
        data = json.loads(clean)

        ad_copy_raw = data.get("ad_copy", "")
        if isinstance(ad_copy_raw, dict):
            ad_copy_val = "\n".join(f"{str(k).replace('_', ' ').title()}: {v}" for k, v in ad_copy_raw.items())
        else:
            ad_copy_val = str(ad_copy_raw)

        return ContentResponse(
            brand_story=str(data.get("brand_story", "")),
            marketing_slogan=str(data.get("marketing_slogan", "")),
            instagram_caption=str(data.get("instagram_caption", "")),
            product_description=str(data.get("product_description", "")),
            ad_copy=ad_copy_val
        )

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse LLM JSON response. Raw: {raw[:300]}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))