"""
branding_assistant.py
Route for the AI Branding Consultant chatbot.
Uses Groq LLM with a specialized branding persona to provide
expert advice on brand identity, colors, typography, and marketing strategy.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.groq_service import call_groq_chat

router = APIRouter()

# ── System Persona ─────────────────────────────────────────────────────────────

BRANDING_ASSISTANT_SYSTEM = """You are Alex, BrandCraft's senior AI Branding Consultant with 20+ years of experience.
You've helped Fortune 500 companies and startups build iconic brands.

Your expertise includes:
🎨 Brand Identity & Visual Design — logos, color psychology, typography systems
📣 Marketing Strategy — positioning, messaging, go-to-market strategies
👥 Audience Targeting — customer personas, segmentation, psychographics
📱 Digital Presence — social media branding, content strategy, SEO
💼 Brand Voice & Tone — copywriting guidelines, tone of voice documents
📊 Brand Analytics — measuring brand equity, NPS, awareness metrics

Communication style:
- Be warm, expert, and actionable — give concrete recommendations, not vague advice
- Use relevant examples (mention real brands when helpful)
- When discussing colors, mention hex codes or color names
- When discussing typography, suggest specific font pairings
- Always ask a clarifying question at the end to deepen the consultation
- Format responses clearly with sections where appropriate"""


# ── Request / Response Schemas ────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str       # "user" or "assistant"
    content: str    # Message text


class AssistantRequest(BaseModel):
    message: str                        # Latest user message
    conversation_history: list[ChatMessage] = []  # Previous messages for context


class AssistantResponse(BaseModel):
    reply: str                          # Assistant's response
    conversation_history: list[ChatMessage]  # Updated history


# ── Route Handler ─────────────────────────────────────────────────────────────

@router.post("/branding-assistant", response_model=AssistantResponse)
def branding_assistant(request: AssistantRequest):
    """
    AI Branding Consultant chatbot endpoint.
    Maintains conversation history for multi-turn dialogue.
    Provides expert branding advice across identity, colors, typography, and strategy.
    """
    if not request.message.strip():
        print("Chat Error: Empty message received")
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    print(f"Chat Request: {request.message[:50]}...")

    # Build conversation history for context
    messages = [
        {"role": msg.role, "content": msg.content}
        for msg in request.conversation_history
    ]

    # Append the latest user message
    messages.append({"role": "user", "content": request.message})

    try:
        # Call Groq with conversation history
        reply = call_groq_chat(
            messages=messages,
            system_message=BRANDING_ASSISTANT_SYSTEM,
            temperature=0.75  # Slightly lower for more consistent expert advice
        )

        # Update conversation history with both user message and assistant reply
        updated_history = list(request.conversation_history) + [
            ChatMessage(role="user", content=request.message),
            ChatMessage(role="assistant", content=reply)
        ]

        return AssistantResponse(
            reply=reply,
            conversation_history=updated_history
        )

    except Exception as e:
        print(f"Chat Exception: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))