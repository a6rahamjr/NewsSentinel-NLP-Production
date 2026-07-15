"""News classification models."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import BaseEstimator
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline

from sentinlp.data.preprocessing import NewsTextCleaner
from sentinlp.utils.config import AppConfig


@dataclass(frozen=True)
class Prediction:
    """Classification prediction."""

    label: str
    confidence: float
    probabilities: dict[str, float]


def build_baseline_pipeline(config: AppConfig) -> Pipeline:
    """Build a simple bag-of-words baseline."""
    return Pipeline(
        steps=[
            ("cleaner", NewsTextCleaner()),
            (
                "vectorizer",
                CountVectorizer(max_features=config.model.baseline_max_features, ngram_range=(1, 1)),
            ),
            ("classifier", MultinomialNB(alpha=0.5)),
        ]
    )


def build_improved_pipeline(config: AppConfig) -> Pipeline:
    """Build the production model with word and character TF-IDF features."""
    features = FeatureUnion(
        transformer_list=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=config.model.word_ngram_range,
                    max_features=config.model.word_max_features,
                    min_df=1,
                    sublinear_tf=True,
                    strip_accents="unicode",
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=config.model.char_ngram_range,
                    max_features=config.model.char_max_features,
                    min_df=1,
                    sublinear_tf=True,
                    strip_accents="unicode",
                ),
            ),
        ]
    )
    classifier = LogisticRegression(
        C=config.model.logistic_c,
        class_weight="balanced",
        max_iter=config.model.max_iter,
        random_state=config.project.seed,
        solver="lbfgs",
    )
    return Pipeline(steps=[("cleaner", NewsTextCleaner()), ("features", features), ("classifier", classifier)])


class NewsClassifier:
    """Serializable classifier wrapper."""

    def __init__(self, pipeline: BaseEstimator, confidence_threshold: float = 0.42) -> None:
        self.pipeline = pipeline
        self.confidence_threshold = confidence_threshold

    def fit(self, texts: list[str], labels: list[str]) -> "NewsClassifier":
        self.pipeline.fit(texts, labels)
        return self

    def predict(self, text: str) -> Prediction:
        probabilities = self.predict_proba([text])[0]
        label = max(probabilities, key=probabilities.get)
        confidence = probabilities[label]
        if confidence < self.confidence_threshold:
            label = "uncertain"
        return Prediction(label=label, confidence=round(confidence, 4), probabilities=probabilities)

    def predict_batch(self, texts: list[str]) -> list[Prediction]:
        return [self.predict(text) for text in texts]

    def predict_labels(self, texts: list[str]) -> list[str]:
        return list(self.pipeline.predict(texts))

    def predict_proba(self, texts: list[str]) -> list[dict[str, float]]:
        classifier = self.pipeline.named_steps["classifier"]
        classes = list(classifier.classes_)
        raw = self.pipeline.predict_proba(texts)
        return [
            {label: round(float(score), 4) for label, score in zip(classes, row, strict=True)}
            for row in raw
        ]

    def top_features(self, label: str, limit: int = 12) -> list[tuple[str, float]]:
        """Return top positive features for a class from a linear model."""
        classifier = self.pipeline.named_steps["classifier"]
        features = self.pipeline.named_steps["features"]
        if not hasattr(classifier, "coef_") or not hasattr(features, "get_feature_names_out"):
            return []

        classes = list(classifier.classes_)
        if label not in classes:
            return []

        class_index = classes.index(label)
        names = np.asarray(features.get_feature_names_out())
        weights = classifier.coef_[class_index]
        top_indices = np.argsort(weights)[-limit:][::-1]
        return [(str(names[idx]), round(float(weights[idx]), 4)) for idx in top_indices]

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)
        return path

    @staticmethod
    def load(path: str | Path) -> "NewsClassifier":
        return joblib.load(path)
