"""
keywords_topics.py
==================
Keyword extraction, topic modelling, word-cloud generation, and sentiment
summary utilities for student feedback analysis.

Functions
---------
get_top_keywords   – TF-IDF keyword extraction
get_topics         – Latent Dirichlet Allocation (LDA) topic modelling
generate_wordcloud – WordCloud object builder
get_sentiment_summary – Sentiment count + percentage summary
"""

from pathlib import Path
from typing import List, Tuple, Dict, Any

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation
from wordcloud import WordCloud

# Our shared text-cleaning utility
try:
    from src.preprocess import clean_text
except ImportError:
    from preprocess import clean_text

# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).parent.parent
_FEEDBACK_PATH = _PROJECT_ROOT / "data" / "feedback.csv"


# ---------------------------------------------------------------------------
# 1. Keyword Extraction via TF-IDF
# ---------------------------------------------------------------------------

def get_top_keywords(feedback_list: List[str], n: int = 15) -> List[Tuple[str, float]]:
    """
    Extract the top-n most important keywords from a list of feedback strings
    using TF-IDF scoring.

    TF-IDF measures how uniquely important a term is across the corpus:
      - High TF  → term appears often in a document
      - High IDF → term appears in few documents (distinctive)

    Parameters
    ----------
    feedback_list : list[str]
        Raw feedback texts.
    n : int
        Number of top keywords to return (default 15).

    Returns
    -------
    list[tuple[str, float]]
        List of (keyword, tfidf_score) tuples, sorted descending by score.
    """
    # Preprocess each feedback string
    cleaned = [clean_text(fb) for fb in feedback_list]
    # Remove empty strings that result from cleaning
    cleaned = [c for c in cleaned if c.strip()]

    if not cleaned:
        return []

    # Fit TF-IDF; we average scores across documents to rank global importance
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), sublinear_tf=True)
    tfidf_matrix = vectorizer.fit_transform(cleaned)

    # Mean TF-IDF score for each term across all documents
    mean_scores = np.asarray(tfidf_matrix.mean(axis=0)).flatten()
    feature_names = vectorizer.get_feature_names_out()

    # Sort by score descending and pick top-n
    sorted_indices = mean_scores.argsort()[::-1][:n]
    keywords = [(feature_names[i], float(mean_scores[i])) for i in sorted_indices]

    return keywords


# ---------------------------------------------------------------------------
# 2. Topic Modelling via LDA
# ---------------------------------------------------------------------------

def get_topics(feedback_list: List[str],
               n_topics: int = 4) -> List[Dict[str, Any]]:
    """
    Discover latent topics in feedback using Latent Dirichlet Allocation (LDA).

    LDA is a probabilistic model that assumes:
      - Each document is a mixture of topics.
      - Each topic is a distribution over words.
    It finds the best topic-word and document-topic distributions jointly.

    Parameters
    ----------
    feedback_list : list[str]
        Raw feedback texts.
    n_topics : int
        Number of topics to discover (default 4).

    Returns
    -------
    list[dict]
        List of dicts, one per topic:
          {"topic_id": int, "words": list[str]}
        where words are the top 8 most representative words for the topic.
    """
    # Preprocess
    cleaned = [clean_text(fb) for fb in feedback_list]
    cleaned = [c for c in cleaned if c.strip()]

    if not cleaned:
        return []

    # CountVectorizer is preferred over TF-IDF for LDA because LDA is a
    # generative count-based model (raw term counts, not weighted frequencies)
    vectorizer = CountVectorizer(max_features=3000, min_df=2, max_df=0.95)
    count_matrix = vectorizer.fit_transform(cleaned)
    feature_names = vectorizer.get_feature_names_out()

    # Fit LDA model
    lda = LatentDirichletAllocation(
        n_components=n_topics,
        random_state=42,
        learning_method="batch",
        max_iter=20,
    )
    lda.fit(count_matrix)

    # Extract top-8 words per topic from the components_ matrix
    # lda.components_[topic_i, word_j] = unnormalised word importance for topic i
    top_words_per_topic = 8
    topics = []
    for topic_id, component in enumerate(lda.components_):
        top_indices = component.argsort()[::-1][:top_words_per_topic]
        top_words = [feature_names[i] for i in top_indices]
        topics.append({"topic_id": topic_id, "words": top_words})

    return topics


# ---------------------------------------------------------------------------
# 3. Word Cloud Generation
# ---------------------------------------------------------------------------

def generate_wordcloud(text_list: List[str]) -> WordCloud:
    """
    Build a WordCloud object from a list of raw text strings.

    The caller is responsible for rendering / saving the WordCloud:
      wc = generate_wordcloud(texts)
      wc.to_file("wordcloud.png")
      # or display with matplotlib: plt.imshow(wc); plt.axis("off"); plt.show()

    Parameters
    ----------
    text_list : list[str]
        Raw text strings (feedback, questions, etc.)

    Returns
    -------
    WordCloud
        A configured, generated WordCloud object.
    """
    # Join all cleaned text into one large string for the word-cloud generator
    combined = " ".join(clean_text(t) for t in text_list if t.strip())

    if not combined.strip():
        # Return a blank WordCloud if no content is available
        combined = "no data"

    wc = WordCloud(
        width=800,
        height=400,
        background_color="white",
        colormap="viridis",
        max_words=150,
        collocations=False,  # avoid duplicate bigrams
    ).generate(combined)

    return wc


# ---------------------------------------------------------------------------
# 4. Sentiment Summary
# ---------------------------------------------------------------------------

def get_sentiment_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute counts and percentage breakdown of each sentiment label in a DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain a 'sentiment' column with values such as
        "positive", "negative", "neutral".

    Returns
    -------
    dict
        {
            "counts":      {"positive": int, "negative": int, "neutral": int, …},
            "percentages": {"positive": float, …},   # values in [0, 100]
            "total":       int
        }
    """
    if "sentiment" not in df.columns:
        raise ValueError("DataFrame must contain a 'sentiment' column.")

    total = len(df)
    counts = df["sentiment"].value_counts().to_dict()

    # Compute percentage for each label; handle empty dataframe gracefully
    percentages = {
        label: round(count / total * 100, 2) if total > 0 else 0.0
        for label, count in counts.items()
    }

    return {"counts": counts, "percentages": percentages, "total": total}


# ---------------------------------------------------------------------------
# __main__ – quick end-to-end test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Load the feedback CSV generated by data/generate_data.py
    print(f"Loading feedback from: {_FEEDBACK_PATH}")
    df = pd.read_csv(_FEEDBACK_PATH)
    feedback_texts = df["feedback"].astype(str).tolist()

    # --- Keywords ---
    print("\n--- Top 15 Keywords (TF-IDF) ---")
    keywords = get_top_keywords(feedback_texts, n=15)
    for word, score in keywords:
        print(f"  {word:<30} {score:.4f}")

    # --- Topics ---
    print("\n--- LDA Topics (n=4) ---")
    topics = get_topics(feedback_texts, n_topics=4)
    for topic in topics:
        print(f"  Topic {topic['topic_id']}: {', '.join(topic['words'])}")

    # --- Word Cloud ---
    print("\n--- Generating Word Cloud ---")
    wc = generate_wordcloud(feedback_texts)
    wc_path = _PROJECT_ROOT / "models" / "wordcloud_preview.png"
    wc.to_file(str(wc_path))
    print(f"  Word cloud saved to: {wc_path}")

    # --- Sentiment Summary ---
    print("\n--- Sentiment Summary ---")
    summary = get_sentiment_summary(df)
    print(f"  Total responses : {summary['total']}")
    for label, count in summary["counts"].items():
        pct = summary["percentages"][label]
        print(f"  {label:<12}: {count:>4} ({pct:.1f}%)")

    print("\nAll tests passed.")
