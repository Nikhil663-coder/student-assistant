"""
sentiment.py
============
Sentiment analysis on student feedback using:
  - Machine-learning pipeline: TF-IDF + Logistic Regression (primary model)
  - VADER (Valence Aware Dictionary and sEntiment Reasoner) baseline

Workflow
--------
1. Load data/feedback.csv (columns: feedback, rating, sentiment)
2. Clean text with preprocess.clean_text()
3. Stratified 80/20 train/test split
4. Build sklearn Pipeline: TfidfVectorizer (unigrams+bigrams) → LogisticRegression
5. Train, evaluate, print metrics
6. Persist model to models/sentiment_model.pkl with joblib
7. Expose predict_sentiment() and predict_sentiment_vader() for inference
"""

import sys
from pathlib import Path
import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Our shared preprocessing function
try:
    from src.preprocess import clean_text
except ImportError:
    from preprocess import clean_text

# ---------------------------------------------------------------------------
# Path constants
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).parent.parent
_FEEDBACK_PATH = _PROJECT_ROOT / "data" / "feedback.csv"
_MODEL_PATH = _PROJECT_ROOT / "models" / "sentiment_model.pkl"

# Threshold for VADER compound score classification
_VADER_POS_THRESHOLD = 0.05
_VADER_NEG_THRESHOLD = -0.05

# Lazy-loaded globals – populated the first time predict_sentiment() is called
_pipeline: Pipeline | None = None
_vader_analyzer: SentimentIntensityAnalyzer | None = None


# ---------------------------------------------------------------------------
# VADER baseline helper
# ---------------------------------------------------------------------------

def _get_vader_analyzer() -> SentimentIntensityAnalyzer:
    """Return a cached VADER analyzer instance."""
    global _vader_analyzer
    if _vader_analyzer is None:
        _vader_analyzer = SentimentIntensityAnalyzer()
    return _vader_analyzer


def predict_sentiment_vader(text: str) -> str:
    """
    Predict sentiment using the VADER rule-based approach.

    VADER returns a compound score in [-1, 1]:
      >= 0.05  → positive
      <= -0.05 → negative
      else     → neutral

    Parameters
    ----------
    text : str
        Raw feedback text.

    Returns
    -------
    str : "positive", "negative", or "neutral"
    """
    analyzer = _get_vader_analyzer()
    compound = analyzer.polarity_scores(text)["compound"]

    if compound >= _VADER_POS_THRESHOLD:
        return "positive"
    elif compound <= _VADER_NEG_THRESHOLD:
        return "negative"
    else:
        return "neutral"


# ---------------------------------------------------------------------------
# ML pipeline – train and evaluate
# ---------------------------------------------------------------------------

def train_and_evaluate(feedback_path: Path = _FEEDBACK_PATH,
                       model_path: Path = _MODEL_PATH) -> Pipeline:
    """
    Train the TF-IDF + Logistic Regression pipeline on feedback data,
    print evaluation metrics, and persist the model.

    Parameters
    ----------
    feedback_path : Path
        CSV with columns: feedback, rating, sentiment
    model_path : Path
        Where to save the trained pipeline (.pkl)

    Returns
    -------
    Pipeline : the fitted sklearn pipeline
    """
    # --- 1. Load data ---
    print(f"[sentiment] Loading feedback data from: {feedback_path}")
    df = pd.read_csv(feedback_path)
    print(f"[sentiment] Rows: {len(df)}, label distribution:\n{df['sentiment'].value_counts()}\n")

    # --- 2. Preprocess text ---
    print("[sentiment] Cleaning text…")
    df["clean_feedback"] = df["feedback"].astype(str).apply(clean_text)

    X = df["clean_feedback"]
    y = df["sentiment"]

    # --- 3. Stratified 80/20 train/test split ---
    # stratify=y ensures each class is proportionally represented in both splits
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"[sentiment] Train size: {len(X_train)}, Test size: {len(X_test)}\n")

    # --- 4. Build sklearn Pipeline ---
    # TfidfVectorizer converts text to a matrix of TF-IDF features.
    #   ngram_range=(1,2): use both unigrams and bigrams (e.g. "not good")
    #   max_features: cap vocabulary to top 10,000 terms
    #   sublinear_tf: apply log normalization to term frequencies
    #
    # LogisticRegression fits a linear decision boundary in TF-IDF space.
    #   C=1.0: regularisation strength (smaller = stronger regularisation)
    #   max_iter=500: enough iterations for convergence
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=10_000,
            sublinear_tf=True
        )),
        ("clf", LogisticRegression(
            C=1.0,
            max_iter=500,
            class_weight="balanced",   # handles class imbalance automatically
            random_state=42
        )),
    ])

    # --- 5. Train ---
    print("[sentiment] Training pipeline…")
    pipeline.fit(X_train, y_train)

    # --- 6. Evaluate ---
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    print("=" * 60)
    print(f"Accuracy : {acc:.4f} ({acc*100:.1f}%)")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred,
                           labels=pipeline.classes_))
    print(f"Classes  : {list(pipeline.classes_)}")
    print("=" * 60)

    # --- 7. Persist model ---
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path)
    print(f"[sentiment] Model saved to: {model_path}\n")

    return pipeline


# ---------------------------------------------------------------------------
# Inference helpers
# ---------------------------------------------------------------------------

def _load_pipeline(model_path: Path = _MODEL_PATH) -> Pipeline:
    """Load the saved pipeline from disk (cached after first call)."""
    global _pipeline
    if _pipeline is None:
        if not model_path.exists():
            raise FileNotFoundError(
                f"Trained model not found at {model_path}. "
                "Run sentiment.py as __main__ first to train it."
            )
        _pipeline = joblib.load(model_path)
    return _pipeline


def predict_sentiment(text: str) -> tuple[str, float]:
    """
    Predict the sentiment of a single feedback string using the trained model.

    Parameters
    ----------
    text : str
        Raw feedback text.

    Returns
    -------
    (label, confidence) : tuple[str, float]
        label      – "positive", "negative", or "neutral"
        confidence – probability of the predicted class in [0, 1]
    """
    pipeline = _load_pipeline()
    cleaned = clean_text(text)

    # predict_proba returns probabilities for each class in pipeline.classes_ order
    proba = pipeline.predict_proba([cleaned])[0]
    best_idx = proba.argmax()
    label = pipeline.classes_[best_idx]
    confidence = float(proba[best_idx])

    return label, confidence


# ---------------------------------------------------------------------------
# Entry point – train, evaluate, and demonstrate predictions
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Train and persist the model
    trained_pipeline = train_and_evaluate()

    # Quick inference demo
    demo_texts = [
        "The professors are amazing and the campus facilities are excellent!",
        "I am very disappointed with the exam scheduling. It is poorly managed.",
        "The cafeteria food is okay, nothing special.",
    ]

    print("\n--- Inference Demo ---")
    for txt in demo_texts:
        label, conf = predict_sentiment(txt)
        vader_label = predict_sentiment_vader(txt)
        print(f"Text    : {txt[:70]}…")
        print(f"  ML    : {label} (confidence={conf:.2f})")
        print(f"  VADER : {vader_label}\n")
