"""Extractive news summarization."""

from __future__ import annotations

from sentinlp.data.preprocessing import split_sentences

KEYWORDS_BY_LABEL = {
    "politics": {"government", "parliament", "minister", "policy", "regierung", "parlament"},
    "economy": {"market", "bank", "inflation", "revenue", "markt", "zinsen"},
    "sports": {"league", "goal", "coach", "match", "tor", "trainer"},
    "technology": {"software", "chip", "cloud", "algorithm", "robotics", "daten"},
    "health": {"hospital", "vaccine", "patient", "clinic", "arzt", "klinik"},
}


class ExtractiveSummarizer:
    """Small extractive summarizer suitable for API responses."""

    def summarize(self, text: str, label: str | None = None, max_sentences: int = 2) -> str:
        sentences = split_sentences(text)
        if not sentences:
            return ""
        if len(sentences) <= max_sentences:
            return " ".join(sentences)

        chosen = [sentences[0]]
        keywords = KEYWORDS_BY_LABEL.get(label or "", set())
        ranked = sorted(
            sentences[1:],
            key=lambda sentence: sum(token in sentence.lower() for token in keywords),
            reverse=True,
        )
        for sentence in ranked:
            if sentence not in chosen:
                chosen.append(sentence)
            if len(chosen) >= max_sentences:
                break
        return " ".join(chosen)
