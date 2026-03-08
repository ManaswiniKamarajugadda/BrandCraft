"""
utils/__init__.py
Utility functions for BrandCraft backend.
"""

import re
import json


def safe_json_parse(text: str) -> dict:
    """
    Safely parse JSON from LLM output that may have markdown fences.
    Strips ```json ... ``` or ``` ... ``` wrappers before parsing.
    """
    # Remove markdown code fences
    clean = re.sub(r"```json\s*", "", text)
    clean = re.sub(r"```\s*", "", clean)
    clean = clean.strip()
    return json.loads(clean)


def truncate_text(text: str, max_chars: int = 500) -> str:
    """Truncate text to a maximum number of characters, adding ellipsis if needed."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "..."


def sanitize_filename(name: str) -> str:
    """Convert a brand name to a safe filename string."""
    # Replace spaces and special chars with underscores
    safe = re.sub(r"[^\w\-]", "_", name)
    return safe.lower()[:50]