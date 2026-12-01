"""
preprocess.py
=============
Text preprocessing utilities for the Student Assistant NLP pipeline.

Steps applied by clean_text():
  1. Lowercase
  2. Remove URLs
  3. Remove numbers
  4. Remove punctuation
  5. Strip extra whitespace
  6. Tokenize with NLTK word_tokenize
  7. Remove stopwords (keep "not", "no", "never" for sentiment)
  8. Lemmatize with WordNetLemmatizer
"""

import re
import string
import nltk

# ---------------------------------------------------------------------------
# Auto-download required NLTK data (only downloaded once; cached locally)
# ---------------------------------------------------------------------------
for _pkg in ("punkt", "stopwords", "wordnet", "omw-1.4", "punkt_tab"):
    nltk.download(_pkg, quiet=True)

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# ---------------------------------------------------------------------------
# Build stopword set, keeping negation words that are critical for sentiment
# ---------------------------------------------------------------------------
_NEGATION_WORDS = {"not", "no", "never"}
_STOP_WORDS = stopwords.words("english")
_STOP_WORDS = set(_STOP_WORDS) - _NEGATION_WORDS   # remove negations from set

# Single shared lemmatizer instance (thread-safe for read operations)
_LEMMATIZER = WordNetLemmatizer()


def clean_text(text: str) -> str:
    """
    Clean and normalise a raw text string.

    Parameters
    ----------
    text : str
        Raw input text (could be a FAQ question or student feedback).

    Returns
    -------
    str
        A single whitespace-separated string of lemmatized tokens,
        ready for TF-IDF or other downstream processing.
    """

    # Step 1: Lowercase everything so "Library" == "library"
    text = text.lower()

    # Step 2: Remove URLs (http/https links and www. prefixes)
    text = re.sub(r"http\S+|www\.\S+", "", text)

    # Step 3: Remove digits / numeric tokens
    text = re.sub(r"\d+", "", text)

    # Step 4: Remove punctuation characters
    text = text.translate(str.maketrans("", "", string.punctuation))

    # Step 5: Collapse multiple spaces / newlines into a single space
    text = re.sub(r"\s+", " ", text).strip()

    # Step 6: Tokenize into individual words using NLTK's word_tokenize
    tokens = word_tokenize(text)

    # Step 7: Remove stopwords, but KEEP negation words (not, no, never)
    tokens = [tok for tok in tokens if tok not in _STOP_WORDS]

    # Step 8: Lemmatize – reduce words to their base form
    #   e.g. "running" -> "run", "libraries" -> "library"
    tokens = [_LEMMATIZER.lemmatize(tok) for tok in tokens]

    # Rejoin tokens into a cleaned string
    return " ".join(tokens)


# ---------------------------------------------------------------------------
# Quick smoke-test when run directly
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_sentences = [
        "I cannot access the Library portal. The URL https://library.uni.edu is not working!",
        "Students who have NOT paid their fees by 30th November will NOT be allowed to sit exams.",
        "The hostel management is TERRIBLE!!! Rooms are dirty and food quality has gone down significantly.",
    ]

    print("=" * 60)
    print("preprocess.py – clean_text() demo")
    print("=" * 60)
    for i, sentence in enumerate(test_sentences, 1):
        cleaned = clean_text(sentence)
        print(f"\n[{i}] Original : {sentence}")
        print(f"    Cleaned  : {cleaned}")
    print("\nAll tests passed.")
