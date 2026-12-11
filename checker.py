"""A small, deterministic checker for whether an answer is grounded in a reference.

This is deliberately a heuristic, not a language model: it compares each answer
sentence with the closest reference sentence and reports the evidence it found.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for",
    "from", "how", "if", "in", "is", "it", "of", "on", "or", "that",
    "the", "their", "this", "to", "was", "we", "what", "when", "with",
}
NEGATIONS = {"not", "no", "never", "cannot", "can't", "isn't", "doesn't", "won't"}


@dataclass
class Verdict:
    claim: str
    verdict: str
    evidence: str | None
    overlap: float


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if part.strip()]


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())
    return {word for word in words if word not in STOPWORDS}


def _negated(text: str) -> bool:
    return bool(_tokens(text) & NEGATIONS) or bool(re.search(r"\b(no|not|never|without)\b", text.lower()))


def check(reference: str, answer: str) -> list[Verdict]:
    """Return one verdict for every sentence-like claim in *answer*.

    Labels are ``supported``, ``partially_supported``, ``contradicted``, or
    ``unsupported``. Scores are based on answer tokens covered by one reference
    sentence; punctuation and common function words are ignored.
    """
    reference_sentences = _sentences(reference)
    reference_tokens = [_tokens(sentence) for sentence in reference_sentences]
    results: list[Verdict] = []

    for claim in _sentences(answer):
        claim_tokens = _tokens(claim)
        if not claim_tokens:
            results.append(Verdict(claim, "unsupported", None, 0.0))
            continue

        best_index, best_overlap = -1, 0.0
        for index, tokens in enumerate(reference_tokens):
            overlap = len(claim_tokens & tokens) / len(claim_tokens)
            if overlap > best_overlap:
                best_index, best_overlap = index, overlap

        evidence = reference_sentences[best_index] if best_index >= 0 else None
        contradiction = (
            best_overlap >= 0.5
            and evidence is not None
            and _negated(claim) != _negated(evidence)
        )
        if contradiction:
            label = "contradicted"
        elif best_overlap >= 0.7:
            label = "supported"
        elif best_overlap >= 0.25:
            label = "partially_supported"
        else:
            label = "unsupported"
        results.append(Verdict(claim, label, evidence, round(best_overlap, 2)))
    return results


def missing_required_facts(answer: str, required_facts: list[str]) -> list[str]:
    """Return required facts that have no sufficiently similar answer claim."""
    answer_tokens = [_tokens(sentence) for sentence in _sentences(answer)]
    missing = []
    for fact in required_facts:
        fact_tokens = _tokens(fact)
        best_overlap = max(
            (len(fact_tokens & claim) / len(fact_tokens) for claim in answer_tokens if fact_tokens),
            default=0.0,
        )
        if best_overlap < 0.7:
            missing.append(fact)
    return missing


def main() -> None:
    parser = argparse.ArgumentParser(description="Check whether an answer is grounded in a reference text.")
    parser.add_argument("--reference", required=True, help="Reference text or path to a .txt file")
    parser.add_argument("--answer", required=True, help="Answer text or path to a .txt file")
    parser.add_argument("--required", action="append", default=[], help="A required fact; repeat for multiple facts")
    args = parser.parse_args()

    def load(value: str) -> str:
        path = Path(value)
        return path.read_text(encoding="utf-8") if path.is_file() else value

    answer = load(args.answer)
    output = {"claims": [asdict(item) for item in check(load(args.reference), answer)]}
    if args.required:
        output["missing_required_facts"] = missing_required_facts(answer, args.required)
    print(json.dumps(output if args.required else output["claims"], indent=2))


if __name__ == "__main__":
    main()
