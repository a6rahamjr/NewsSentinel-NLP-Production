"""Text cleaning and lightweight language utilities."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable

from sklearn.base import BaseEstimator, TransformerMixin

GERMAN_HINTS = {
    "der",
    "die",
    "das",
    "und",
    "mit",
    "wurde",
    "wurden",
    "regierung",
    "unternehmen",
    "berlin",
    "munchen",
}
GERMAN_MARKS = ("\u00e4", "\u00f6", "\u00fc", "\u00df")

URL_RE = re.compile(r"https?://\S+|www\.\S+", flags=re.IGNORECASE)
EMAIL_RE = re.compile(r"\b\S+@\S+\.\S+\b")
HTML_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Normalize unicode, remove control noise, and collapse whitespace."""
    text = unicodedata.normalize("NFKC", str(text))
    text = URL_RE.sub(" ", text)
    text = EMAIL_RE.sub(" ", text)
    text = HTML_RE.sub(" ", text)
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = re.sub(r"([!?.,])\1{2,}", r"\1\1", text)
    return SPACE_RE.sub(" ", text).strip()


def split_sentences(text: str) -> list[str]:
    """Split text into simple sentence units."""
    cleaned = normalize_text(text)
    if not cleaned:
        return []
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", cleaned) if part.strip()]


def detect_language(text: str) -> str:
    """Detect English versus German with deterministic lexical hints."""
    cleaned = normalize_text(text).lower()
    tokens = re.findall(r"[a-zA-Z]+", cleaned)
    if not tokens:
        return "unknown"

    german_chars = sum(cleaned.count(ch) for ch in GERMAN_MARKS)
    hint_hits = sum(1 for token in tokens if token in GERMAN_HINTS)
    if german_chars or hint_hits >= 2:
        return "de"
    return "en"


class NewsTextCleaner(BaseEstimator, TransformerMixin):
    """scikit-learn transformer that cleans raw news text."""

    def fit(self, x: Iterable[str], y: Iterable[str] | None = None) -> "NewsTextCleaner":
        return self

    def transform(self, x: Iterable[str]) -> list[str]:
        return [normalize_text(item) for item in x]
