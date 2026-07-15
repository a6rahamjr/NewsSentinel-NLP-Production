"""Classification metric helpers."""

from __future__ import annotations

from dataclasses import dataclass

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
)


@dataclass(frozen=True)
class ClassificationMetrics:
    """Serializable metric set."""

    accuracy: float
    macro_f1: float
    balanced_accuracy: float
    matthews_corrcoef: float
    per_class: dict[str, dict[str, float]]
    confusion_matrix: list[list[int]]
    sample_count: int

    def to_dict(self) -> dict:
        return {
            "accuracy": self.accuracy,
            "macro_f1": self.macro_f1,
            "balanced_accuracy": self.balanced_accuracy,
            "matthews_corrcoef": self.matthews_corrcoef,
            "per_class": self.per_class,
            "confusion_matrix": self.confusion_matrix,
            "sample_count": self.sample_count,
        }


def compute_classification_metrics(
    y_true: list[str], y_pred: list[str], labels: list[str]
) -> ClassificationMetrics:
    """Compute stable multiclass metrics."""
    report = classification_report(
        y_true,
        y_pred,
        labels=labels,
        output_dict=True,
        zero_division=0,
    )
    per_class = {
        label: {
            "precision": round(float(report[label]["precision"]), 4),
            "recall": round(float(report[label]["recall"]), 4),
            "f1": round(float(report[label]["f1-score"]), 4),
            "support": int(report[label]["support"]),
        }
        for label in labels
    }
    return ClassificationMetrics(
        accuracy=round(float(accuracy_score(y_true, y_pred)), 4),
        macro_f1=round(float(f1_score(y_true, y_pred, labels=labels, average="macro")), 4),
        balanced_accuracy=round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        matthews_corrcoef=round(float(matthews_corrcoef(y_true, y_pred)), 4),
        per_class=per_class,
        confusion_matrix=confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        sample_count=len(y_true),
    )
