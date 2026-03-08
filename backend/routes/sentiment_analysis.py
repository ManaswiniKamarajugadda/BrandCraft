"""
sentiment_analysis.py
Route for analyzing customer review sentiment using HuggingFace Transformers.
Supports both single and batch analysis.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.huggingface_service import analyze_sentiment, analyze_batch_sentiment

router = APIRouter()


# ── Request / Response Schemas ────────────────────────────────────────────────

class SentimentRequest(BaseModel):
    text: str                   # Single review/feedback text


class BatchSentimentRequest(BaseModel):
    texts: list[str]            # Multiple review texts


class SentimentResult(BaseModel):
    label: str                  # "Positive", "Negative", or "Neutral"
    score: float                # Confidence score (0.0 to 1.0)
    confidence_percent: str     # Human-readable confidence, e.g. "92.3%"


class SentimentResponse(BaseModel):
    text: str
    result: SentimentResult
    summary: str                # Human-readable summary sentence


class BatchSentimentResponse(BaseModel):
    results: list[dict]
    summary: dict               # Aggregated stats (counts, avg confidence)


# ── Route Handlers ────────────────────────────────────────────────────────────

@router.post("/analyze-sentiment", response_model=SentimentResponse)
def sentiment_analysis(request: SentimentRequest):
    """
    Analyze the sentiment of a single customer review or feedback text.
    Uses HuggingFace's RoBERTa-based sentiment classifier.
    """
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    try:
        result = analyze_sentiment(request.text)

        # Generate a human-readable summary
        emoji_map = {"Positive": "😊", "Negative": "😞", "Neutral": "😐"}
        emoji = emoji_map.get(result["label"], "")
        summary = (
            f"{emoji} This review is {result['label'].lower()} "
            f"with {result['confidence_percent']} confidence."
        )

        return SentimentResponse(
            text=request.text,
            result=SentimentResult(**result),
            summary=summary
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-sentiment/batch", response_model=BatchSentimentResponse)
def batch_sentiment_analysis(request: BatchSentimentRequest):
    """
    Analyze sentiment for multiple reviews at once.
    Returns individual results plus aggregated statistics.
    """
    if not request.texts:
        raise HTTPException(status_code=400, detail="Texts list cannot be empty.")

    if len(request.texts) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 texts per batch request.")

    try:
        results = analyze_batch_sentiment(request.texts)

        # Calculate aggregate statistics
        label_counts = {"Positive": 0, "Negative": 0, "Neutral": 0}
        total_score = 0.0

        for r in results:
            label_counts[r["label"]] = label_counts.get(r["label"], 0) + 1
            total_score += r["score"]

        avg_confidence = round(total_score / len(results), 4)
        dominant_sentiment = max(label_counts, key=label_counts.get)

        summary = {
            "total_reviews": len(results),
            "label_counts": label_counts,
            "dominant_sentiment": dominant_sentiment,
            "average_confidence": f"{round(avg_confidence * 100, 1)}%"
        }

        return BatchSentimentResponse(results=results, summary=summary)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))