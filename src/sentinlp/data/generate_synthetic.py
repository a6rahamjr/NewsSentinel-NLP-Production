"""Reproducible synthetic multilingual news corpus generation."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd


PEOPLE = [
    "Anna Keller",
    "Markus Weber",
    "Sofia Grant",
    "Jonas Fischer",
    "Elena Moretti",
    "David Stein",
]
ORGS = [
    "Novanta Systems",
    "GreenGrid Energy",
    "Union Bank",
    "Metro Health Institute",
    "QuantumWorks",
    "FC Rheinburg",
]
LOCATIONS = ["Berlin", "Hamburg", "Munich", "Frankfurt", "Brussels", "Zurich", "Vienna"]


EN_TEMPLATES = {
    "politics": [
        "{person} said the government in {location} approved a coalition reform after parliament debated border security, public services, and budget oversight.",
        "The ministry in {location} announced a diplomatic agreement as {org} advised lawmakers on sanctions, migration, and defense planning.",
    ],
    "economy": [
        "{org} reported stronger quarterly revenue in {location} as inflation eased, investors welcomed exports, and the central bank held rates steady.",
        "Analysts said {person} expects the market to recover after a banking merger, supply chain relief, and new manufacturing orders.",
    ],
    "sports": [
        "{org} defeated the league leaders in {location} after a late goal, disciplined defense, and an aggressive second half press.",
        "Coach {person} praised the team after the championship match, noting training intensity, possession, and a decisive penalty save.",
    ],
    "technology": [
        "{org} launched an analytics platform in {location} with faster chips, cloud security, and privacy controls for enterprise clients.",
        "Researchers led by {person} released a quantum computing prototype that improved data processing, robotics, and satellite network reliability.",
    ],
    "health": [
        "{org} opened a new vaccine research center in {location} as doctors tracked hospital capacity, prevention campaigns, and patient recovery.",
        "{person} said public health officials expanded mental health services, cancer screening, and digital patient records across regional clinics.",
    ],
}


DE_TEMPLATES = {
    "politics": [
        "{person} sagte, die Regierung in {location} habe eine Koalitionsreform beschlossen, nachdem das Parlament ueber Sicherheit, Verwaltung und Haushalt beraten hatte.",
        "Das Ministerium in {location} kuendigte ein diplomatisches Abkommen an, waehrend {org} Abgeordnete zu Sanktionen, Migration und Verteidigung beriet.",
    ],
    "economy": [
        "{org} meldete in {location} hoehere Quartalserloese, weil die Inflation sank, Exporte stiegen und die Zentralbank die Zinsen stabil hielt.",
        "Analysten sagten, {person} erwarte eine Markterholung nach einer Bankenfusion, besseren Lieferketten und neuen Industrieauftraegen.",
    ],
    "sports": [
        "{org} besiegte in {location} den Tabellenfuehrer nach einem spaeten Tor, stabiler Abwehr und starkem Pressing in der zweiten Halbzeit.",
        "Trainer {person} lobte die Mannschaft nach dem Meisterschaftsspiel fuer Trainingsintensitaet, Ballbesitz und einen entscheidenden gehaltenen Elfmeter.",
    ],
    "technology": [
        "{org} startete in {location} eine Plattform fuer kuenstliche Intelligenz mit schnelleren Chips, Cloud-Sicherheit und Datenschutz fuer Unternehmen.",
        "Forscher um {person} stellten einen Quantencomputer-Prototyp vor, der Datenverarbeitung, Robotik und Satellitennetze verlaesslicher machte.",
    ],
    "health": [
        "{org} eroeffnete in {location} ein neues Impfstoffzentrum, waehrend Aerzte Krankenhauskapazitaeten, Praevention und Genesung beobachteten.",
        "{person} sagte, Gesundheitsbehoerden bauten psychische Versorgung, Krebsfrueherkennung und digitale Patientenakten in regionalen Kliniken aus.",
    ],
}


TOPIC_TERMS = {
    "politics": ["election", "minister", "policy", "parliament", "coalition"],
    "economy": ["market", "stocks", "revenue", "inflation", "bank"],
    "sports": ["league", "match", "goal", "coach", "championship"],
    "technology": ["software", "chip", "cloud", "robotics", "algorithm"],
    "health": ["hospital", "vaccine", "clinic", "patient", "doctor"],
}


@dataclass(frozen=True)
class GenerationConfig:
    """Controls corpus generation."""

    labels: list[str]
    languages: list[str]
    samples_per_class: int
    seed: int


def _entity_annotations(text: str, person: str, org: str, location: str) -> list[dict[str, int | str]]:
    annotations: list[dict[str, int | str]] = []
    for label, value in (("PER", person), ("ORG", org), ("LOC", location)):
        start = text.find(value)
        if start >= 0:
            annotations.append({"text": value, "label": label, "start": start, "end": start + len(value)})
    return annotations


def generate_news_corpus(config: GenerationConfig) -> pd.DataFrame:
    """Generate a deterministic balanced multilingual news corpus."""
    rng = random.Random(config.seed)
    rows: list[dict[str, str]] = []
    base_time = datetime(2026, 1, 1, tzinfo=timezone.utc)

    for label in config.labels:
        for sample_idx in range(config.samples_per_class):
            language = config.languages[sample_idx % len(config.languages)]
            templates = EN_TEMPLATES if language == "en" else DE_TEMPLATES
            template = rng.choice(templates[label])
            person = rng.choice(PEOPLE)
            org = rng.choice(ORGS)
            location = rng.choice(LOCATIONS)
            text = template.format(person=person, org=org, location=location)

            terms = rng.sample(TOPIC_TERMS[label], k=3)
            tail = (
                " Editors highlighted "
                if language == "en"
                else " Redakteure betonten "
            ) + ", ".join(terms) + "."
            text = f"{text}{tail}"
            title = f"{label.title()} update from {location}" if language == "en" else f"{label.title()} Bericht aus {location}"

            rows.append(
                {
                    "id": f"{label}-{language}-{sample_idx:04d}",
                    "title": title,
                    "text": text,
                    "label": label,
                    "language": language,
                    "source": rng.choice(["wire", "regional", "analysis"]),
                    "published_at": (base_time + timedelta(hours=len(rows))).isoformat(),
                    "entities": json.dumps(_entity_annotations(text, person, org, location)),
                }
            )

    frame = pd.DataFrame(rows)
    return frame.sample(frac=1.0, random_state=config.seed).reset_index(drop=True)


def write_news_corpus(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Persist a generated corpus to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return path
