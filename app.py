
import streamlit as st
import pandas as pd
from ai_engine.trigger_analyzer import identify_potential_triggers

from ai_engine.trend_analyzer import analyze_trends
from ai_engine.emotion_analyzer import analyze_emotion
from ai_engine.sentiment_analyzer import analyze_sentiment

from database.database import (
    initialize_database,
    save_entry,
    get_recent_entries,
    get_all_entries
)


# Page configuration
st.set_page_config(
    page_title="NOVA | Wellness Companion",
    page_icon="🌱",
    layout="wide"
)


# Initialize database
initialize_database()


# Main application
st.title("🌱 Welcome to NOVA")
st.subheader("Your personal AI wellness companion")

st.write(
    "A safe space to understand your emotions, "
    "reflect on your experiences and build healthier habits."
)

st.divider()


# Mood check-in
st.header("How are you feeling today?")

mood = st.select_slider(
    "Choose your current mood",
    options=[
        "Very Low",
        "Low",
        "Okay",
        "Good",
        "Very Good"
    ],
    value="Okay"
)


# Daily reflection
st.divider()
st.header("Daily Reflection")

reflection = st.text_area(
    "What's on your mind today?",
    placeholder="Write anything you'd like to share..."
)


# Save entry and analyse emotions
if st.button("Save My Entry", type="primary"):

    if reflection.strip():

        with st.spinner("NOVA is analysing your reflection..."):

            emotions = analyze_emotion(reflection)
            sentiment = analyze_sentiment(reflection)

        # Get strongest emotion
        top_emotion = emotions[0] if emotions else None

        # Save results in database
        save_entry(
            mood,
            reflection,
            top_emotion["label"] if top_emotion else None,
            float(top_emotion["score"]) if top_emotion else None,
            sentiment["label"] if sentiment else None,
            float(sentiment["score"]) if sentiment else None,
            entry_type="journal"
        )

        st.success("Your entry has been saved! 🌱")

        # Emotion analysis
        st.subheader("🧠 Emotion Analysis")

        if top_emotion:

            st.write(
                f"Detected emotion: "
                f"**{top_emotion['label'].title()}**"
            )

            st.progress(float(top_emotion["score"]))

            st.caption(
                f"Prediction score: "
                f"{top_emotion['score'] * 100:.2f}%"
            )

        # Sentiment analysis
        st.subheader("💭 Sentiment Analysis")

        if sentiment:

            st.write(
                f"Detected sentiment: "
                f"**{sentiment['label'].title()}**"
            )

            st.progress(float(sentiment["score"]))

            st.caption(
                f"Prediction score: "
                f"{sentiment['score'] * 100:.2f}%"
            )

        st.info(
            "These are exploratory AI predictions, "
            "not medical diagnoses or clinical assessments."
        )

    else:
        st.warning("Please write a reflection before saving.")


# Previous entries
st.divider()
st.header("📖 Your Previous Entries")

entries = get_recent_entries()

if entries:

    for entry in entries:

        (
            entry_id,
            entry_mood,
            entry_reflection,
            created_at,
            emotion,
            emotion_score,
            sentiment_label,
            sentiment_score,
            entry_type
        ) = entry

        with st.expander(
            f"Entry #{entry_id} | {entry_mood} | {created_at[:10]}"
        ):

            st.write("**Your reflection:**")

            st.caption("Entry type: Journal")

            st.write(entry_reflection)

            st.write(
                f"🧠 Emotion: "
                f"**{emotion.title() if emotion else 'Not available'}**"
            )

            if emotion_score is not None:
                st.caption(
                    f"Emotion prediction score: "
                    f"{emotion_score * 100:.2f}%"
                )

            st.write(
                f"💭 Sentiment: "
                f"**{sentiment_label.title() if sentiment_label else 'Not available'}**"
            )

            if sentiment_score is not None:
                st.caption(
                    f"Sentiment prediction score: "
                    f"{sentiment_score * 100:.2f}%"
                )

else:
    st.info("No entries yet. Your journey starts today!")


# Disclaimer
st.divider()

st.caption(
    "NOVA supports emotional self-reflection. "
    "It does not provide medical diagnoses."
)


# Emotional Trends Dashboard
st.divider()

st.header("📊 Your Emotional Trends")

all_entries = get_all_entries()

trend_data = analyze_trends(all_entries)

if not trend_data.empty:

    st.subheader("Daily Reflection Activity")

    activity_chart = trend_data.set_index("date")

    st.bar_chart(
        activity_chart["total_entries"],
        x_label="Date",
        y_label="Number of Reflections"
    )

    st.subheader("Positive vs Negative Sentiment")

    sentiment_chart = trend_data.set_index("date")

    st.line_chart(
        sentiment_chart[
            ["positive_percentage", "negative_percentage"]
        ],
        x_label="Date",
        y_label="Percentage"
    )

    st.subheader("Dominant Emotions by Day")

    st.dataframe(
        trend_data,
        use_container_width=True,
        hide_index=True
    )

    # Advanced Emotional Pattern Insights
    st.divider()

    st.subheader("🧠 Emotional Pattern Insights")

    # Overall emotion frequency
    emotion_frequency = trend_data.attrs.get(
        "emotion_frequency", {}
    )

    st.write("**Overall Emotion Distribution**")

    if emotion_frequency:
        emotion_df = pd.DataFrame(
            list(emotion_frequency.items()),
            columns=["Emotion", "Frequency (%)"]
        )

        st.bar_chart(
            emotion_df.set_index("Emotion")
        )
    else:
        st.info("Not enough emotion data yet.")

    # Recurring emotions
    recurring_emotions = trend_data.attrs.get(
        "recurring_emotions", {}
    )

    st.write("**Recurring Emotions Across Days**")

    if recurring_emotions:
        recurring_df = pd.DataFrame(
            list(recurring_emotions.items()),
            columns=["Emotion", "Days Detected"]
        )

        st.dataframe(
            recurring_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Recurring emotional patterns will appear here.")

    # Sentiment trend direction
    sentiment_trend = trend_data.attrs.get(
        "sentiment_trend", {}
    )

    st.write("**Sentiment Trend Direction**")

    if sentiment_trend:
        st.json(sentiment_trend)
    else:
        st.info(
            "More data across different days is needed "
            "to identify sentiment direction."
        )
    
    # Potential Trigger Insights
    st.divider()

    st.subheader("🔎 Potential Trigger Insights")

    trigger_data = identify_potential_triggers(
        all_entries
    )

    if not trigger_data.empty:

        st.write(
            "Explore themes appearing in your reflections "
            "and their associated emotional patterns."
        )

        st.dataframe(
            trigger_data,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "These are exploratory associations based on "
            "journal keywords, not confirmed causes or "
            "clinical conclusions."
        )

    else:
        st.info(
            "Potential themes will appear here as "
            "you add more reflections."
        )

else:
    st.info(
        "Your emotional trends will appear here "
        "as you save more reflections."
    )
