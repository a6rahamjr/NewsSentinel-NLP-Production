"""Rule-assisted entity extraction for multilingual news text."""

from __future__ import annotations

import re
from dataclasses import dataclass

from sentinlp.data.generate_synthetic import LOCATIONS, ORGS, PEOPLE
from sentinlp.data.preprocessing import normalize_text


@dataclass(frozen=True)
class Entity:
    """Named entity with character offsets."""

    text: str
    label: str
    start: int
    end: int
    confidence: float


class GazetteerEntityExtractor:
    """Deterministic entity extraction using gazetteers plus capitalization fallback."""

    def __init__(self) -> None:
        self.gazetteer = {
            "PER": PEOPLE,
            "ORG": ORGS,
            "LOC": LOCATIONS,
        }
        self.capitalized_phrase = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\b")

    def extract(self, text: str) -> list[Entity]:
        cleaned = normalize_text(text)
        entities: list[Entity] = []

        for label, values in self.gazetteer.items():
            for value in values:
                pattern = re.compile(rf"\b{re.escape(value)}\b", flags=re.IGNORECASE)
                for match in pattern.finditer(cleaned):
                    entities.append(
                        Entity(
                            text=cleaned[match.start() : match.end()],
                            label=label,
                            start=match.start(),
                            end=match.end(),
                            confidence=0.98,
                        )
                    )

        for match in self.capitalized_phrase.finditer(cleaned):
            phrase = match.group(1)
            if any(entity.start <= match.start() < entity.end for entity in entities):
                continue
            label = "ORG" if any(term in phrase for term in ("Bank", "Systems", "Institute")) else "MISC"
            entities.append(
                Entity(
                    text=phrase,
                    label=label,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.72,
                )
            )

        return sorted(_dedupe_entities(entities), key=lambda item: (item.start, item.end))


def _dedupe_entities(entities: list[Entity]) -> list[Entity]:
    best_by_span: dict[tuple[int, int], Entity] = {}
    for entity in entities:
        key = (entity.start, entity.end)
        current = best_by_span.get(key)
        if current is None or entity.confidence > current.confidence:
            best_by_span[key] = entity
    return list(best_by_span.values())
