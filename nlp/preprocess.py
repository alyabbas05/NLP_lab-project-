"""
nlp/preprocess.py
─────────────────
Text preprocessing utilities using NLTK:
  - Lowercase
  - Tokenization
  - Stopword removal
  - Lemmatization
"""

import re
import nltk

# Auto-download required NLTK corpora on first run
for corpus in ("punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"):
    nltk.download(corpus, quiet=True)

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

_stop_words = set(stopwords.words("english"))
_lemmatizer = WordNetLemmatizer()


def preprocess(text: str, return_tokens: bool = False):
    """
    Clean and normalise a text string.

    Parameters
    ----------
    text : str
        Raw input text.
    return_tokens : bool
        If True  → returns a list of cleaned tokens.
        If False → returns a single cleaned string (default).

    Returns
    -------
    str | list[str]
    """
    if not isinstance(text, str):
        text = str(text)

    # 1. Lowercase
    text = text.lower()

    # 2. Remove non-alphabetic characters (keep spaces)
    text = re.sub(r"[^a-z\s]", " ", text)

    # 3. Tokenize
    tokens = word_tokenize(text)

    # 4. Remove stopwords + lemmatize
    tokens = [
        _lemmatizer.lemmatize(tok)
        for tok in tokens
        if tok.isalpha() and tok not in _stop_words
    ]

    if return_tokens:
        return tokens

    return " ".join(tokens)
