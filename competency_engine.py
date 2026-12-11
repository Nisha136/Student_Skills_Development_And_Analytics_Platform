"""Transparent evidence aggregation for the Student Skills Development Platform.

This is an interpretable baseline, not a clinically/academically validated model.
Scores are percentages; only faculty-verified records should be supplied.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import sqrt
from typing import Iterable

@dataclass(frozen=True)
class EvidencePoint:
    score: float
    max_score: float = 100.0
    source: str = "Other"

SOURCE_WEIGHTS = {
    "Faculty assessment": 1.0,
    "Offline practical": 1.0,
    "Viva": 1.0,
    "Rubric evaluation": 1.0,
    "Project evaluation": 1.0,
    "Platform Quiz": 0.65,
    "Coding assessment": 0.85,
}


def estimate_competency(evidence: Iterable[EvidencePoint], prior: float = 50.0,
                        prior_strength: float = 2.0) -> dict:
    """Return weighted estimate, evidence count, confidence and uncertainty.

    A weak prior prevents a single observation from being treated as certainty.
    The confidence indicator is n_eff/(n_eff+prior_strength), not a probability.
    """
    if not 0 <= prior <= 100 or prior_strength <= 0:
        raise ValueError("prior must be 0..100 and prior_strength must be positive")
    points = list(evidence)
    clean = []
    for p in points:
        if p.max_score <= 0 or not (0 <= p.score <= p.max_score):
            continue
        weight = SOURCE_WEIGHTS.get(p.source, 0.5)
        clean.append((100.0 * p.score / p.max_score, weight))
    if not clean:
        return {"estimate": round(prior, 2), "evidence_count": 0,
                "effective_count": 0.0, "confidence": 0.0,
                "uncertainty": 50.0, "observed_mean": None}
    sw = sum(w for _, w in clean)
    observed = sum(v*w for v, w in clean) / sw
    effective_n = sw
    estimate = (prior*prior_strength + observed*effective_n) / (prior_strength+effective_n)
    confidence = effective_n/(effective_n+prior_strength)
    variance = sum(w*(v-observed)**2 for v,w in clean)/sw
    uncertainty = min(50.0, sqrt(variance)*(1-confidence) + 50.0*(1-confidence))
    return {"estimate": round(estimate, 2), "evidence_count": len(clean),
            "effective_count": round(effective_n, 2),
            "confidence": round(confidence, 3),
            "uncertainty": round(uncertainty, 2),
            "observed_mean": round(observed, 2)}


def development_priority(estimate: dict) -> dict:
    """Rank lower estimated competency higher, discounting low-confidence gaps."""
    gap = 100.0 - estimate["estimate"]
    confidence = estimate["confidence"]
    priority = gap * (0.5 + 0.5*confidence)
    return {"gap": round(gap, 2), "priority": round(priority, 2),
            "reason": ("Limited verified evidence; gather more evidence" if estimate["evidence_count"] == 0
                      else f"Estimated competency {estimate['estimate']:.1f}% with {estimate['evidence_count']} verified evidence record(s)")}
