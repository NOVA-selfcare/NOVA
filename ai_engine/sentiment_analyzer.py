
from transformers import pipeline

MODEL_NAME = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"

sentiment_classifier = None


def load_sentiment_model():
    global sentiment_classifier

    if sentiment_classifier is None:
        sentiment_classifier = pipeline(
            "sentiment-analysis",
            model=MODEL_NAME,
            device=-1
        )

    return sentiment_classifier


def analyze_sentiment(text):
    if not text or not text.strip():
        return None

    classifier = load_sentiment_model()

    result = classifier(text)[0]

    return {
        "label": result["label"],
        "score": result["score"]
    }
