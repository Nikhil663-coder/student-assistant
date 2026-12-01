"""
chatbot.py
==========
FAQ Chatbot for the Student Assistant application.

How it works
------------
* Loads FAQ question-answer pairs from data/faq.csv.
* Preprocesses every question with clean_text() from preprocess.py.
* Fits a TF-IDF (Term Frequency – Inverse Document Frequency) vectorizer
  on those cleaned questions.
* At query time:
    1. Cleans the user's query with the same pipeline.
    2. Transforms it into a TF-IDF vector.
    3. Computes cosine similarity between the query vector and every FAQ vector.
    4. Returns the answer whose question has the highest similarity score.
    5. If the best score < 0.3 (low confidence), returns a fallback message.

TF-IDF recap
------------
  TF(t, d)  = (occurrences of term t in doc d) / (total terms in d)
  IDF(t)    = log( N / df(t) )   where N = number of docs, df = doc frequency

Cosine similarity between two vectors A and B:
  sim(A, B) = (A · B) / (||A|| × ||B||)
  Range: 0 (orthogonal / no overlap) → 1 (identical)
"""

from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Import our shared text-cleaning utility
try:
    from src.preprocess import clean_text
except ImportError:
    from preprocess import clean_text

# ---------------------------------------------------------------------------
# Path helper – resolve data/ relative to this file's grandparent (project root)
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).parent.parent
_FAQ_PATH = _PROJECT_ROOT / "data" / "faq.csv"

# Fallback response shown when no FAQ is similar enough to the query
_FALLBACK = "Sorry, I couldn't find that. Please contact the admin office."
_CONFIDENCE_THRESHOLD = 0.3


class FAQChatbot:
    """
    TF-IDF–based FAQ retrieval chatbot.

    Attributes
    ----------
    df : pd.DataFrame
        The raw FAQ dataframe (columns: question, answer).
    vectorizer : TfidfVectorizer
        Fitted TF-IDF vectorizer.
    tfidf_matrix : sparse matrix
        TF-IDF vectors for every FAQ question.
    """

    def __init__(self, faq_path: Path = _FAQ_PATH):
        """
        Load the FAQ CSV, preprocess questions, and fit the TF-IDF vectorizer.

        Parameters
        ----------
        faq_path : Path
            Path to the FAQ CSV file (must have 'question' and 'answer' columns).
        """
        # Load FAQ data
        self.df = pd.read_csv(faq_path)

        # Validate required columns
        for col in ("question", "answer"):
            if col not in self.df.columns:
                raise ValueError(f"FAQ CSV is missing the '{col}' column.")

        # Preprocess every question using our NLP pipeline
        self.df["clean_question"] = self.df["question"].astype(str).apply(clean_text)

        # Build TF-IDF matrix over all cleaned FAQ questions.
        # sublinear_tf=True dampens term frequencies with log(1+tf) to reduce
        # the effect of very frequent words.
        self.vectorizer = TfidfVectorizer(sublinear_tf=True)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df["clean_question"])

        print(f"[FAQChatbot] Loaded {len(self.df)} FAQs from {faq_path.name}")

    def load_faqs(self):
        """Ensure FAQs are loaded (no-op since __init__ loads them)."""
        return self

    def get_answer(self, user_query: str) -> tuple[str, float]:
        """
        Find the most relevant FAQ answer for a user query.

        Parameters
        ----------
        user_query : str
            The raw question typed by the student.

        Returns
        -------
        (answer, score) : tuple[str, float]
            answer – the matched FAQ answer (or fallback string).
            score  – cosine similarity score in [0, 1].
        """
        # Clean the query through the same pipeline used on FAQ questions
        cleaned_query = clean_text(user_query)

        # If the query is empty after cleaning, return fallback immediately
        if not cleaned_query.strip():
            return _FALLBACK, 0.0

        # Transform the query into a TF-IDF vector using the FITTED vectorizer
        query_vec = self.vectorizer.transform([cleaned_query])

        # Compute cosine similarity between query and every FAQ question vector
        # Result shape: (1, n_faqs)
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        # Find the index with the highest similarity score
        best_idx = int(similarities.argmax())
        best_score = float(similarities[best_idx])

        # Apply confidence threshold – too low means no good match found
        if best_score < _CONFIDENCE_THRESHOLD:
            return _FALLBACK, best_score

        # Return the matched answer alongside its similarity score
        answer = self.df.iloc[best_idx]["answer"]
        return str(answer), best_score


# ---------------------------------------------------------------------------
# Interactive CLI loop – run directly with: python src/chatbot.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    chatbot = FAQChatbot()

    print("\n" + "=" * 60)
    print("Student Assistant FAQ Chatbot")
    print("Type 'quit' or 'exit' to stop.")
    print("=" * 60 + "\n")

    while True:
        try:
            query = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if query.lower() in ("quit", "exit", ""):
            print("Goodbye!")
            break

        answer, score = chatbot.get_answer(query)
        print(f"Bot [confidence={score:.2f}]: {answer}\n")
