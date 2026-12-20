"""Holdout verification, counterexample search, prediction, and conjecture ranking."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence

from .discoverers import CandidateConjecture
from .expr import format_fraction


@dataclass(frozen=True)
class Conjecture:
    """A verified (not proved) or refuted conjecture with scoring metadata."""

    statement: str
    category: str
    status: str  # "VERIFIED" | "REFUTED"
    score: float
    complexity: int
    train_passed: int
    holdout_passed: int
    holdout_total: int
    counterexample_n: Optional[int] = None
    counterexample_value: Optional[int] = None
    detail: str = ""
    predicted_next: List[str] = field(default_factory=list)

    def format_line(self) -> str:
        badge = "[VERIFIED]" if self.status == "VERIFIED" else "[REFUTED] "
        if self.status == "VERIFIED":
            evidence = f"holdout {self.holdout_passed}/{self.holdout_total}"
            if self.predicted_next:
                evidence += f" | next: {', '.join(self.predicted_next)}"
        else:
            evidence = f"refuted at n={self.counterexample_n} (value={self.counterexample_value})"
        return f"{badge} (score {self.score:5.1f} | {self.category:<14}) {self.statement}  [{evidence}]"


def _compute_predictions(
    candidate: CandidateConjecture,
    full_seq: Sequence[int],
    start_idx: int,
    indices: Optional[Sequence[int]],
    count: int = 3,
) -> List[str]:
    if candidate.predictor is None or not full_seq:
        return []
    idx_list = list(indices) if indices is not None else [start_idx + i for i in range(len(full_seq))]
    # Only extrapolate along contiguous index sequences
    if len(idx_list) >= 2 and not all(idx_list[i + 1] - idx_list[i] == 1 for i in range(len(idx_list) - 1)):
        return []

    history = list(full_seq)
    next_n = idx_list[-1] + 1
    out: List[str] = []
    for _ in range(count):
        try:
            pred = candidate.predictor(history, next_n)
        except (ZeroDivisionError, OverflowError, IndexError, ValueError):
            break
        if pred is None:
            break
        out.append(format_fraction(pred))
        if pred.denominator == 1:
            history.append(pred.numerator)
            next_n += 1
        else:
            break
    return out


def verify_conjecture(
    candidate: CandidateConjecture,
    full_seq: Sequence[int],
    start_idx: int,
    train_len: int,
    indices: Optional[Sequence[int]] = None,
) -> Conjecture:
    """Evaluate a candidate across training and holdout ranges."""
    checker = candidate.checker
    total = len(full_seq)
    train_passed = 0
    holdout_passed = 0
    holdout_total = max(0, total - train_len)
    counterexample_n: Optional[int] = None
    counterexample_val: Optional[int] = None

    if checker is None:
        return Conjecture(
            statement=candidate.statement,
            category=candidate.category,
            status="REFUTED",
            score=0.0,
            complexity=candidate.complexity,
            train_passed=0,
            holdout_passed=0,
            holdout_total=holdout_total,
            detail="No verifier attached",
        )

    for idx in range(total):
        ok = False
        try:
            ok = bool(checker(full_seq, idx))
        except (ZeroDivisionError, OverflowError, IndexError, ValueError):
            ok = False

        if ok:
            if idx < train_len:
                train_passed += 1
            else:
                holdout_passed += 1
        elif counterexample_n is None:
            counterexample_n = indices[idx] if indices is not None else start_idx + idx
            counterexample_val = full_seq[idx]

    verified = counterexample_n is None
    detail = candidate.detail
    predicted_next: List[str] = []
    if verified:
        # Occam's razor: high accuracy + holdout evidence + low complexity
        holdout_bonus = min(30.0, holdout_total * 2.5)
        parsimony = max(0.0, 20.0 - candidate.complexity * 1.5)
        category_bonus = {
            "multiplicative": 22.0,
            "additive": 22.0,
            "divisibility": 21.0,
            "prime_law": 21.0,
            "polynomial": 20.0,
            "exponential": 20.0,
            "factorial": 20.0,
            "recurrence": 19.0,
            "generating_fn": 18.0,
            "cross_identity": 22.0,
            "parity": 18.0,
            "congruence": 14.0,
            "modular_period": 10.0,
            "inequality": 10.0,
        }.get(candidate.category, 10.0)
        score = round(min(100.0, 30.0 + holdout_bonus + parsimony + category_bonus), 1)
        if holdout_total == 0:
            score = min(score, 45.0)
            detail = f"{detail} (no holdout verification)".strip()
        predicted_next = _compute_predictions(candidate, full_seq, start_idx, indices)
    else:
        frac = (train_passed + holdout_passed) / max(1, total)
        score = round(frac * 25.0, 1)

    return Conjecture(
        statement=candidate.statement,
        category=candidate.category,
        status="VERIFIED" if verified else "REFUTED",
        score=score,
        complexity=candidate.complexity,
        train_passed=train_passed,
        holdout_passed=holdout_passed,
        holdout_total=holdout_total,
        counterexample_n=counterexample_n,
        counterexample_value=counterexample_val,
        detail=detail,
        predicted_next=predicted_next,
    )
