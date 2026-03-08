"""
huggingface_service.py
Service layer for HuggingFace Transformers-based NLP tasks.
Primarily used for sentiment analysis of customer reviews.
"""

from transformers import pipeline
import torch

# Global pipeline instance (loaded once at startup to save time)
_sentiment_pipeline = None


def get_sentiment_pipeline():
    """
    Lazily initialize and return the sentiment analysis pipeline.
    Uses 'cardiffnlp/twitter-roberta-base-sentiment-latest' – a robust
    model trained on social media text, great for reviews and feedback.
    """
    global _sentiment_pipeline

    if _sentiment_pipeline is None:
        print("Loading sentiment analysis model... (first-time only)")
        # Use CPU by default; switch to "cuda" if GPU is available
        device = 0 if torch.cuda.is_available() else -1
        _sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="cardiffnlp/twitter-roberta-base-sentiment-latest",
            device=device,
            truncation=True,
            max_length=512
        )
        print("Sentiment model loaded successfully.")

    return _sentiment_pipeline


def analyze_sentiment(text: str) -> dict:
    """
    Analyze the sentiment of a given text string.

    Args:
        text: Customer review or feedback text

    Returns:
        dict with keys: label (Positive/Negative/Neutral), score (confidence 0-1)
    """
    try:
        pipe = get_sentiment_pipeline()
        result = pipe(text)[0]

        # Normalize label names from model-specific to user-friendly format
        label_map = {
            "LABEL_0": "Negative",
            "LABEL_1": "Neutral",
            "LABEL_2": "Positive",
            "NEGATIVE": "Negative",
            "NEUTRAL": "Neutral",
            "POSITIVE": "Positive",
        }

        label = label_map.get(result["label"].upper(), result["label"].capitalize())
        score = round(result["score"], 4)

        return {
            "label": label,
            "score": score,
            "confidence_percent": f"{round(score * 100, 1)}%"
        }

    except Exception as e:
        raise RuntimeError(f"HuggingFace sentiment analysis error: {str(e)}")


def analyze_batch_sentiment(texts: list) -> list:
    """
    Analyze sentiment for multiple texts at once.

    Args:
        texts: List of strings to analyze

    Returns:
        List of sentiment result dicts
    """
    try:
        pipe = get_sentiment_pipeline()
        results = pipe(texts, truncation=True, max_length=512)

        label_map = {
            "LABEL_0": "Negative",
            "LABEL_1": "Neutral",
            "LABEL_2": "Positive",
            "NEGATIVE": "Negative",
            "NEUTRAL": "Neutral",
            "POSITIVE": "Positive",
        }

        return [
            {
                "text": texts[i],
                "label": label_map.get(r["label"].upper(), r["label"].capitalize()),
                "score": round(r["score"], 4),
                "confidence_percent": f"{round(r['score'] * 100, 1)}%"
            }
            for i, r in enumerate(results)
        ]

    except Exception as e:
        raise RuntimeError(f"Batch sentiment analysis error: {str(e)}")