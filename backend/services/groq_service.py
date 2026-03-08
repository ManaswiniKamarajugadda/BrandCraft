"""
groq_service.py
Service layer for interacting with the Groq API using LLaMA 3.1 model.
Groq provides ultra-fast inference for open-source LLMs.
"""

import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Groq client with API key from environment
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Default model – LLaMA 3.1 8B Instant for best quality responses
DEFAULT_MODEL = "llama-3.1-8b-instant"


def call_groq(prompt: str, system_message: str = None, temperature: float = 0.8, max_tokens: int = 2048) -> str:
    """
    Send a prompt to Groq API and return the response text.

    Args:
        prompt: The user message/question
        system_message: Optional system role instruction to shape model behavior
        temperature: Creativity level (0=deterministic, 1=very creative)
        max_tokens: Maximum tokens in the response

    Returns:
        str: The model's response text
    """
    messages = []

    # Add system message if provided
    if system_message:
        messages.append({"role": "system", "content": system_message})

    # Add user prompt
    messages.append({"role": "user", "content": prompt})

    try:
        # Call Groq API
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        # Extract and return the text response
        return response.choices[0].message.content

    except Exception as e:
        raise RuntimeError(f"Groq API error: {str(e)}")


def call_groq_chat(messages: list, system_message: str = None, temperature: float = 0.7) -> str:
    """
    Send a multi-turn conversation to Groq API (for chatbot use cases).

    Args:
        messages: List of {"role": "user"/"assistant", "content": "..."} dicts
        system_message: System role instruction
        temperature: Creativity level

    Returns:
        str: The model's response text
    """
    full_messages = []

    if system_message:
        full_messages.append({"role": "system", "content": system_message})

    full_messages.extend(messages)

    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=full_messages,
            temperature=temperature,
            max_tokens=1024,
        )
        return response.choices[0].message.content

    except Exception as e:
        raise RuntimeError(f"Groq API error: {str(e)}")