import re
import pandas as pd


# Project-defined reflection themes
THEME_KEYWORDS = {
    "Studies / Work": [
        "study", "studies", "exam", "exams", "college",
        "school", "assignment", "project", "work",
        "office", "deadline", "career"
    ],
    "Relationships": [
        "friend", "friends", "friendship", "relationship",
        "partner", "boyfriend", "girlfriend", "love",
        "argument", "breakup"
    ],
    "Family": [
        "family", "mother", "father", "mom", "dad",
        "brother", "sister", "parents", "home"
    ],
    "Sleep / Energy": [
        "sleep", "sleeping", "tired", "exhausted",
        "fatigue", "insomnia", "energy", "rest"
    ],
    "Health": [
        "health", "sick", "illness", "pain",
        "headache", "hospital", "exercise"
    ],
    "Social Life": [
        "friends", "party", "social", "meeting",
        "people", "alone", "lonely", "outing"
    ]
}


def identify_potential_triggers(entries):

    if not entries:
        return pd.DataFrame()

    columns = [
        "id",
        "mood",
        "reflection",
        "created_at",
        "emotion",
        "emotion_score",
        "sentiment",
        "sentiment_score",
        "entry_type"
    ]

    df = pd.DataFrame(entries, columns=columns)

    df = df.dropna(subset=["reflection"])

    if df.empty:
        return pd.DataFrame()

    df["reflection"] = (
        df["reflection"].astype(str).str.lower()
    )

    results = []

    for theme, keywords in THEME_KEYWORDS.items():

        matching_entries = df[
            df["reflection"].apply(
                lambda text: any(
                    re.search(
                        r"\b" + re.escape(keyword) + r"\b",
                        text
                    )
                    for keyword in keywords
                )
            )
        ]

        if matching_entries.empty:
            continue

        total = len(matching_entries)

        valid_sentiment = (
            matching_entries["sentiment"]
            .dropna()
            .astype(str)
            .str.lower()
        )

        if not valid_sentiment.empty:
            negative_percentage = round(
                valid_sentiment.eq("negative").mean() * 100,
                2
            )
        else:
            negative_percentage = None

        dominant_emotion = (
            matching_entries["emotion"]
            .dropna()
            .mode()
        )

        results.append({
            "Theme": theme,
            "Entries": total,
            "Negative Sentiment (%)": (
                negative_percentage
                if negative_percentage is not None
                else "Not available"
            ),
            "Most Common Emotion": (
                dominant_emotion.iloc[0]
                if not dominant_emotion.empty
                else "Not available"
            )
        })

    return pd.DataFrame(results)
