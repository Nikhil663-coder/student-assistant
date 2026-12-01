"""
app.py – Streamlit entry-point for the Student Feedback Assistant.

Three pages accessible via the sidebar:
  1. 🎓 Student Assistant – FAQ chatbot
  2. 📝 Analyze Feedback  – sentiment analysis on custom text
  3. 📊 Dashboard         – aggregate analytics on feedback data

Run with:
    streamlit run app.py
"""

import sys
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Make sure project root and src/ are on the import path
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")          # non-interactive backend – safe for Streamlit

# ---------------------------------------------------------------------------
# Optional src imports (graceful degradation if models not trained yet)
# ---------------------------------------------------------------------------
try:
    from src.chatbot import FAQChatbot
    _CHATBOT_AVAILABLE = True
except ImportError as e:
    _CHATBOT_AVAILABLE = False
    _CHATBOT_ERR = str(e)

try:
    from src.sentiment import predict_sentiment, predict_sentiment_vader
    _SENTIMENT_AVAILABLE = True
except ImportError as e:
    _SENTIMENT_AVAILABLE = False
    _SENTIMENT_ERR = str(e)

try:
    from src.preprocess import clean_text
    _PREPROCESS_AVAILABLE = True
except ImportError as e:
    _PREPROCESS_AVAILABLE = False
    _PREPROCESS_ERR = str(e)

try:
    from src.keywords_topics import (
        get_top_keywords,
        get_topics,
        generate_wordcloud,
        get_sentiment_summary,
    )
    _KW_AVAILABLE = True
except ImportError as e:
    _KW_AVAILABLE = False
    _KW_ERR = str(e)

try:
    from src.utils import init_db, save_feedback, load_feedback_db, export_to_csv
    _UTILS_AVAILABLE = True
    init_db()          # idempotent – creates DB if it doesn't exist
except ImportError as e:
    _UTILS_AVAILABLE = False
    _UTILS_ERR = str(e)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Student Feedback Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
PAGES = ["🎓 Student Assistant", "📝 Analyze Feedback", "📊 Dashboard"]

with st.sidebar:
    st.image(
        "https://img.icons8.com/fluency/96/student-male.png",
        width=80,
    )
    st.title("Student Assistant")
    st.markdown("---")
    page = st.radio("Navigate to", PAGES, label_visibility="collapsed")
    st.markdown("---")
    st.caption("Built with Streamlit · NLP Project")

# ===========================================================================
# PAGE 1 – 🎓 Student Assistant (FAQ chatbot)
# ===========================================================================
if page == PAGES[0]:
    st.header("🎓 Student Assistant", divider="blue")
    st.markdown(
        "Ask me anything about exams, fees, attendance, library, hostel, "
        "placements, scholarships and more!"
    )

    # ---- Cached chatbot resource ----
    @st.cache_resource(show_spinner="Loading FAQ knowledge base …")
    def load_chatbot():
        if not _CHATBOT_AVAILABLE:
            return None
        return FAQChatbot()

    bot = load_chatbot()

    if bot is None:
        st.error(
            "⚠️ Chatbot module could not be loaded.\n\n"
            f"**Reason:** {_CHATBOT_ERR if not _CHATBOT_AVAILABLE else 'Unknown error'}\n\n"
            "Make sure `data/faq.csv` exists and all dependencies are installed."
        )
    else:
        # Initialise chat history
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # Welcome message on first load
        if not st.session_state.chat_history:
            st.session_state.chat_history.append(
                {
                    "role": "assistant",
                    "content": (
                        "👋 Hi! I'm your Student Assistant. "
                        "You can ask me about exam schedules, fee payments, attendance, "
                        "library timings, hostel facilities, placements, and much more. "
                        "How can I help you today?"
                    ),
                    "score": None,
                }
            )

        # Render chat history
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("score") is not None:
                    st.caption(f"Similarity score: {msg['score']:.3f}")

        # Accept new user input
        user_input = st.chat_input("Ask a question …")
        if user_input:
            # Display user message immediately
            with st.chat_message("user"):
                st.markdown(user_input)
            st.session_state.chat_history.append(
                {"role": "user", "content": user_input, "score": None}
            )

            # Get bot answer
            with st.chat_message("assistant"):
                with st.spinner("Thinking …"):
                    answer, score = bot.get_answer(user_input)
                st.markdown(answer)
                st.caption(f"Similarity score: {score:.3f}")

            st.session_state.chat_history.append(
                {"role": "assistant", "content": answer, "score": score}
            )

# ===========================================================================
# PAGE 2 – 📝 Analyze Feedback
# ===========================================================================
elif page == PAGES[1]:
    st.header("📝 Analyze Feedback", divider="green")
    st.markdown(
        "Enter student feedback below. The model will predict sentiment, "
        "show confidence, and compare with the VADER baseline."
    )

    feedback_text = st.text_area(
        "Student Feedback",
        placeholder="e.g. The professors are very helpful and the library resources are excellent …",
        height=150,
    )

    analyze_btn = st.button("🔍 Analyze", type="primary")

    if analyze_btn:
        if not feedback_text.strip():
            st.warning("Please enter some feedback text before clicking Analyze.")
        else:
            with st.spinner("Analysing …"):
                # ---- Sentiment prediction ----
                if _SENTIMENT_AVAILABLE:
                    label, confidence = predict_sentiment(feedback_text)
                else:
                    st.error(
                        f"⚠️ Sentiment model not available: "
                        f"{_SENTIMENT_ERR if not _SENTIMENT_AVAILABLE else 'Unknown'}\n\n"
                        "Train the model first: `python src/sentiment.py`"
                    )
                    label, confidence = "unknown", 0.0

                # ---- VADER baseline ----
                if _SENTIMENT_AVAILABLE:
                    try:
                        vader_label = predict_sentiment_vader(feedback_text)
                    except Exception:
                        vader_label = "unavailable"
                else:
                    vader_label = "unavailable"

                # ---- Cleaned text ----
                if _PREPROCESS_AVAILABLE:
                    cleaned = clean_text(feedback_text)
                else:
                    cleaned = feedback_text.lower()

            # ---- Display results ----
            st.markdown("### Results")

            col1, col2 = st.columns([1, 2])

            with col1:
                # Coloured sentiment badge
                _BADGE_COLORS = {
                    "positive": "🟢",
                    "negative": "🔴",
                    "neutral":  "🟡",
                    "unknown":  "⚪",
                }
                badge = _BADGE_COLORS.get(label.lower(), "⚪")
                st.metric("Predicted Sentiment", f"{badge} {label.capitalize()}")
                st.metric("VADER Baseline", vader_label.capitalize())

            with col2:
                st.markdown(f"**Confidence:** {confidence * 100:.1f} %")
                st.progress(float(confidence))

            st.markdown("**Cleaned Text:**")
            st.code(cleaned, language=None)

            # ---- Save to SQLite ----
            if _UTILS_AVAILABLE and label != "unknown":
                try:
                    save_feedback(feedback_text, label, confidence)
                    st.success("✅ Feedback saved to database.")
                except Exception as ex:
                    st.warning(f"Could not save to database: {ex}")

# ===========================================================================
# PAGE 3 – 📊 Dashboard
# ===========================================================================
elif page == PAGES[2]:
    st.header("📊 Feedback Dashboard", divider="orange")

    # ---- Data source selection ----
    data_source = st.radio(
        "Data source",
        ["Use default feedback.csv", "Upload a CSV"],
        horizontal=True,
    )

    df: pd.DataFrame | None = None
    DEFAULT_CSV = PROJECT_ROOT / "data" / "feedback.csv"

    if data_source == "Use default feedback.csv":
        if DEFAULT_CSV.exists():
            @st.cache_data(show_spinner="Loading feedback.csv …")
            def _load_default_csv(path: str) -> pd.DataFrame:
                return pd.read_csv(path)

            df = _load_default_csv(str(DEFAULT_CSV))
        else:
            st.error(
                f"Default CSV not found at `{DEFAULT_CSV}`. "
                "Run `python data/generate_data.py` to generate it."
            )
    else:
        uploaded = st.file_uploader("Upload feedback CSV", type=["csv"])
        if uploaded is not None:
            df = pd.read_csv(uploaded)

    if df is None:
        st.info("Select or upload a dataset to view the dashboard.")
        st.stop()

    # ---- Normalise expected columns ----
    df.columns = df.columns.str.strip().str.lower()

    # Determine the feedback text column
    _TEXT_COL = next(
        (c for c in ["feedback", "text", "review", "comment"] if c in df.columns),
        df.columns[0],
    )
    # Determine the sentiment column
    _SENT_COL = next(
        (c for c in ["sentiment", "label", "category"] if c in df.columns),
        None,
    )
    # Determine the rating column
    _RATING_COL = next(
        (c for c in ["rating", "score", "stars"] if c in df.columns),
        None,
    )

    st.markdown(f"**{len(df):,} feedback records loaded** | text column: `{_TEXT_COL}`")

    # ==== Row 1: metrics ====================================================
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("Total Records", f"{len(df):,}")
    with col_b:
        if _RATING_COL:
            avg_rating = df[_RATING_COL].mean()
            st.metric("Average Rating", f"{avg_rating:.2f} / 5")
        else:
            st.metric("Average Rating", "N/A")
    with col_c:
        if _SENT_COL:
            positive_pct = (df[_SENT_COL].str.lower() == "positive").mean() * 100
            st.metric("Positive Feedback", f"{positive_pct:.1f} %")

    st.markdown("---")

    # ==== Row 2: Pie + Keywords bar =========================================
    col_left, col_right = st.columns(2)

    # ---- Sentiment Pie Chart ----
    with col_left:
        st.subheader("Sentiment Distribution")
        if _SENT_COL:
            sent_counts = df[_SENT_COL].str.lower().value_counts()
            _PIE_COLORS = {
                "positive": "#4CAF50",
                "neutral":  "#FFC107",
                "negative": "#F44336",
            }
            colors = [_PIE_COLORS.get(lbl, "#90CAF9") for lbl in sent_counts.index]

            fig_pie, ax_pie = plt.subplots(figsize=(4, 4))
            ax_pie.pie(
                sent_counts.values,
                labels=[l.capitalize() for l in sent_counts.index],
                autopct="%1.1f%%",
                startangle=140,
                colors=colors,
            )
            ax_pie.set_title("Sentiment Breakdown")
            st.pyplot(fig_pie)
            plt.close(fig_pie)
        else:
            st.info("No `sentiment` column found in the dataset.")

    # ---- Top Keywords Bar Chart ----
    with col_right:
        st.subheader("Top Keywords")
        if _KW_AVAILABLE:
            @st.cache_data(show_spinner="Extracting keywords …")
            def _cached_keywords(texts):
                return get_top_keywords(list(texts))

            feedback_list = df[_TEXT_COL].dropna().astype(str).tolist()
            kw_data = _cached_keywords(tuple(feedback_list))

            if kw_data:
                words, scores = zip(*kw_data)
                fig_bar, ax_bar = plt.subplots(figsize=(5, 4))
                ax_bar.barh(list(words)[::-1], list(scores)[::-1], color="#42A5F5")
                ax_bar.set_xlabel("TF-IDF Score")
                ax_bar.set_title("Top 15 Keywords")
                plt.tight_layout()
                st.pyplot(fig_bar)
                plt.close(fig_bar)
        else:
            st.info(
                f"⚠️ Keywords module unavailable: "
                f"{_KW_ERR if not _KW_AVAILABLE else 'Unknown'}"
            )

    st.markdown("---")

    # ==== Row 3: Word Cloud =================================================
    st.subheader("Word Cloud")
    if _KW_AVAILABLE:
        @st.cache_data(show_spinner="Generating word cloud …")
        def _cached_wordcloud(texts):
            return generate_wordcloud(list(texts))

        wc = _cached_wordcloud(tuple(df[_TEXT_COL].dropna().astype(str).tolist()))
        fig_wc, ax_wc = plt.subplots(figsize=(10, 4))
        ax_wc.imshow(wc, interpolation="bilinear")
        ax_wc.axis("off")
        ax_wc.set_title("Feedback Word Cloud")
        plt.tight_layout()
        st.pyplot(fig_wc)
        plt.close(fig_wc)
    else:
        st.info("Word cloud unavailable – install wordcloud package.")

    st.markdown("---")

    # ==== Row 4: LDA Topics =================================================
    st.subheader("LDA Topic Modelling")
    if _KW_AVAILABLE:
        @st.cache_data(show_spinner="Running LDA …")
        def _cached_topics(texts):
            return get_topics(list(texts))

        topics = _cached_topics(tuple(df[_TEXT_COL].dropna().astype(str).tolist()))
        for i, topic in enumerate(topics, 1):
            with st.expander(f"Topic {i}"):
                words = topic.get("words", [])
                st.markdown(
                    " · ".join([f"**{w}**" for w in words])
                    if words
                    else "_No words found_"
                )
    else:
        st.info("LDA topics unavailable – keywords_topics module not loaded.")

    st.markdown("---")

    # ==== Row 5: SQLite download ============================================
    st.subheader("SQLite Feedback Store")
    if _UTILS_AVAILABLE:
        db_df = load_feedback_db()
        if db_df.empty:
            st.info(
                "No feedback has been saved yet. "
                "Use the **📝 Analyze Feedback** page to add entries."
            )
        else:
            st.dataframe(db_df, use_container_width=True)
            csv_bytes = db_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download SQLite data as CSV",
                data=csv_bytes,
                file_name="feedback_db_export.csv",
                mime="text/csv",
            )
    else:
        st.warning(f"Utils module unavailable: {_UTILS_ERR if not _UTILS_AVAILABLE else ''}")
