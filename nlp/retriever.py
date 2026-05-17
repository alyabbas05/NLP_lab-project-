"""
nlp/retriever.py
────────────────
TF-IDF based FAQ retriever.

- Downloads MakTek/Customer_support_faqs_dataset from Hugging Face
- Falls back to a built-in sample list if no internet
- Saves a local backup to data/dataset.json
- Exposes get_top_k_answers(question, k=3)
"""

import os
import json
import pathlib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from nlp.preprocess import preprocess

# ── Built-in fallback Q/A sample ─────────────────────────────────────────────
_FALLBACK_QA = [
    {
        "question": "What is your return policy?",
        "answer": (
            "You can return any item within 30 days of purchase for a full "
            "refund, provided it is unused and in its original packaging."
        ),
    },
    {
        "question": "How do I track my order?",
        "answer": (
            "Once your order ships, you will receive a tracking number via "
            "email. Use it on our website's order-tracking page."
        ),
    },
    {
        "question": "How can I cancel my order?",
        "answer": (
            "You can cancel an order within 24 hours of placing it by "
            "visiting your account order history and clicking 'Cancel'."
        ),
    },
    {
        "question": "Do you offer international shipping?",
        "answer": (
            "Yes, we ship to over 50 countries. International delivery takes "
            "7–14 business days depending on destination."
        ),
    },
    {
        "question": "How do I reset my password?",
        "answer": (
            "Click 'Forgot Password' on the login page and enter your email. "
            "You will receive a reset link within a few minutes."
        ),
    },
    {
        "question": "What payment methods do you accept?",
        "answer": (
            "We accept Visa, MasterCard, American Express, PayPal, and "
            "Apple Pay."
        ),
    },
    {
        "question": "How do I contact customer support?",
        "answer": (
            "You can reach us via live chat on our website, by email at "
            "support@example.com, or by phone at 1-800-000-0000."
        ),
    },
    {
        "question": "Is my personal information secure?",
        "answer": (
            "Yes, we use industry-standard SSL encryption and never sell "
            "your personal data to third parties."
        ),
    },
    {
        "question": "Can I change my shipping address after placing an order?",
        "answer": (
            "Address changes are possible within 2 hours of placing the order. "
            "Please contact support immediately if you need to update it."
        ),
    },
    {
        "question": "What do I do if I receive a damaged item?",
        "answer": (
            "Please take a photo of the damaged item and contact our support "
            "team within 48 hours. We will arrange a replacement or refund."
        ),
    },
]

# ── Data loading ──────────────────────────────────────────────────────────────
DATA_DIR = pathlib.Path("data")
DATASET_PATH = DATA_DIR / "dataset.json"


def _load_from_hub() -> pd.DataFrame:
    """Download dataset from Hugging Face and return as DataFrame."""
    from datasets import load_dataset  # lazy import

    ds = load_dataset("MakTek/Customer_support_faqs_dataset", split="train")
    df = ds.to_pandas()
    return df


def _detect_columns(df: pd.DataFrame):
    """Auto-detect question / answer column names."""
    q_candidates = ["question", "Question", "query", "Query", "input", "Input"]
    a_candidates = ["answer", "Answer", "response", "Response", "output", "Output"]

    q_col = next((c for c in q_candidates if c in df.columns), None)
    a_col = next((c for c in a_candidates if c in df.columns), None)

    if q_col is None or a_col is None:
        cols = list(df.columns)
        q_col = cols[0]
        a_col = cols[1] if len(cols) > 1 else cols[0]

    return q_col, a_col


def _load_dataset() -> pd.DataFrame:
    """Load dataset: Hub → local cache → built-in fallback."""
    # 1. Try Hugging Face Hub
    try:
        print("[retriever] Downloading dataset from Hugging Face…")
        df = _load_from_hub()
        q_col, a_col = _detect_columns(df)
        df = df.rename(columns={q_col: "question", a_col: "answer"})[
            ["question", "answer"]
        ]
        df.dropna(subset=["question", "answer"], inplace=True)
        df.reset_index(drop=True, inplace=True)

        # Save local backup
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        df.to_json(DATASET_PATH, orient="records", lines=True, force_ascii=False)
        print(f"[retriever] Dataset saved to {DATASET_PATH} ({len(df)} rows)")
        return df

    except Exception as hub_err:
        print(f"[retriever] Hub download failed: {hub_err}")

    # 2. Try local cache
    if DATASET_PATH.exists():
        try:
            print("[retriever] Loading from local cache…")
            df = pd.read_json(DATASET_PATH, orient="records", lines=True)
            print(f"[retriever] Loaded {len(df)} rows from cache")
            return df
        except Exception as cache_err:
            print(f"[retriever] Cache load failed: {cache_err}")

    # 3. Built-in fallback
    print("[retriever] Using built-in fallback Q/A sample")
    return pd.DataFrame(_FALLBACK_QA)


# ── Build TF-IDF index ────────────────────────────────────────────────────────
print("[retriever] Building TF-IDF index…")
_df = _load_dataset()
_df["processed_question"] = _df["question"].apply(preprocess)

_vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
_tfidf_matrix = _vectorizer.fit_transform(_df["processed_question"])
print(f"[retriever] TF-IDF matrix: {_tfidf_matrix.shape}")


# ── Public API ────────────────────────────────────────────────────────────────
def get_top_k_answers(question: str, k: int = 3) -> list[dict]:
    """
    Return the top-k most relevant Q/A pairs for a given question.

    Parameters
    ----------
    question : str
    k        : int  (default 3)

    Returns
    -------
    list of dict with keys: 'question', 'answer', 'score'
    """
    processed = preprocess(question)
    if not processed.strip():
        # Empty after preprocessing – return first k items
        return _df.head(k)[["question", "answer"]].assign(score=0.0).to_dict("records")

    vec = _vectorizer.transform([processed])
    sims = cosine_similarity(vec, _tfidf_matrix).flatten()

    top_indices = sims.argsort()[::-1][:k]
    results = []
    for idx in top_indices:
        results.append(
            {
                "question": _df.iloc[idx]["question"],
                "answer": _df.iloc[idx]["answer"],
                "score": float(sims[idx]),
            }
        )
    return results
