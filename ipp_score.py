"""IPP scoring for one entity at one turn (Applied Sciences 16, 3680, §4.5.2)."""

from collections.abc import Iterable
from typing import NamedTuple


# Heuristic type weights from the published paper, not population statistics.
QUASI_WEIGHTS = {
    "DOB": 3.0,
    "ZIP5": 2.5,
    "LOCATION": 2.0,
    "OCCUPATION": 1.5,
    "ORG": 1.5,
    "SCHOOL": 1.5,
    "AGE": 1.0,
    "GENDER": 0.5,
    "MARITAL_STATUS": 0.5,
    "FAMILY_STRUCTURE": 0.5,
}
IPP_THETA = 4.5

# Alternative labels used by the research pipeline.
ALIASES = {
    "LOC": "LOCATION",
    "ROLE": "OCCUPATION",
    "ORGANIZATION": "ORG",
    "AGE_BAND": "AGE",
}


class IPPResult(NamedTuple):
    score: float
    is_danger: bool
    explanation: str


def compute_ipp_score(active_attrs: Iterable[str]) -> IPPResult:
    """Evaluate RULE_A on the current quasi-identifier types for one entity.

    The caller supplies the active evidence at this turn. Repeated mentions
    or updates of a value contribute only once per canonical type. Unknown
    labels raise ValueError so a typo cannot silently lower the score.
    """
    if isinstance(active_attrs, str):
        raise TypeError("Pass a collection of labels, e.g. ['AGE'].")

    types = set()
    for attr in active_attrs:
        label = attr.strip().upper()
        label = ALIASES.get(label, label)
        if label not in QUASI_WEIGHTS:
            raise ValueError(f"Unknown quasi-identifier type: {label!r}")
        types.add(label)

    # Equation (4). Both bonuses apply from the third distinct type onward.
    d = len(types)
    base = sum((QUASI_WEIGHTS[label] for label in types), 0.0)
    bonus = 0.0
    if d >= 2:
        bonus += 0.5
    if d >= 3:
        bonus += 1.0

    score = base + bonus
    # Equation (2) uses a strict inequality. Equality at 4.5 does not trigger.
    is_danger = score > IPP_THETA
    explanation = f"types={d}, base={base:.1f}, bonus={bonus:.1f}"
    return IPPResult(score, is_danger, explanation)
