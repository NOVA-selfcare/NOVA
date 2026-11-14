
from transformers import pipeline

# NOVA's emotion detection model
MODEL_NAME = "bhadresh-savani/distilbert-base-uncased-emotion"

# Load the model on CPU
emotion_classifier = None


def load_emotion_model():
    global emotion_classifier

    if emotion_classifier is None:
        emotion_classifier = pipeline(
            "text-classification",
            model=MODEL_NAME,
            device=-1
        )

    return emotion_classifier


def analyze_emotion(text):
    if not text or not text.strip():
        return None

    classifier = load_emotion_model()

    results = classifier(
        text,
        top_k=None
    )

    results = sorted(
        results,
        key=lambda item: item["score"],
        reverse=True
    )

    return results
