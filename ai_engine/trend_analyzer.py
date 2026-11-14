
import pandas as pd


def analyze_trends(entries):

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

    # Convert timestamps to Indian local dates
    df["created_at"] = pd.to_datetime(
        df["created_at"],
        utc=True,
        errors="coerce"
    )

    df = df.dropna(subset=["created_at"])

    df["date"] = (
        df["created_at"]
        .dt.tz_convert("Asia/Kolkata")
        .dt.date
    )

    # Clean AI labels
    df["emotion"] = df["emotion"].str.lower()
    df["sentiment"] = df["sentiment"].str.lower()

    # Daily entry count
    daily = df.groupby("date").size().to_frame(
        "total_entries"
    )

    # Most frequently detected emotion each day
    emotion_counts = (
        df.dropna(subset=["emotion"])
        .groupby(["date", "emotion"])
        .size()
        .reset_index(name="count")
    )

    if not emotion_counts.empty:

        dominant = (
            emotion_counts.sort_values(
                ["date", "count"],
                ascending=[True, False]
            )
            .drop_duplicates("date")
            .set_index("date")["emotion"]
        )

        daily["dominant_emotion"] = dominant

    # Daily sentiment percentages
    sentiment_counts = (
        df.dropna(subset=["sentiment"])
        .groupby(["date", "sentiment"])
        .size()
        .unstack(fill_value=0)
    )

    for label in ["positive", "negative"]:

        if label not in sentiment_counts.columns:
            sentiment_counts[label] = 0

    total = sentiment_counts.sum(axis=1).replace(0, 1)

    sentiment_counts["positive_percentage"] = (
        sentiment_counts["positive"] / total * 100
    )

    sentiment_counts["negative_percentage"] = (
        sentiment_counts["negative"] / total * 100
    )

    daily = daily.join(
        sentiment_counts[
            ["positive_percentage", "negative_percentage"]
        ],
        how="left"
    )

    return daily.reset_index()
