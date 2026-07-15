"""Hyperparameter tuning for the improved classifier."""

from __future__ import annotations

from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline

from sentinlp.utils.config import AppConfig


def tune_pipeline(pipeline: Pipeline, texts: list[str], labels: list[str], config: AppConfig) -> tuple[Pipeline, dict]:
    """Run a compact grid search and return the best estimator."""
    param_grid = {
        "features__word_tfidf__ngram_range": [(1, 1), (1, 2)],
        "classifier__C": [1.0, config.model.logistic_c],
    }
    search = GridSearchCV(
        estimator=pipeline,
        param_grid=param_grid,
        cv=config.training.tuning_cv,
        scoring="f1_macro",
        n_jobs=None,
    )
    search.fit(texts, labels)
    return search.best_estimator_, {
        "best_score": round(float(search.best_score_), 4),
        "best_params": search.best_params_,
    }
