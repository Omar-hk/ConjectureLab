"""Holdout verification, counterexample search, and conjecture ranking."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

from .discoverers import CandidateConjecture


@dataclass(frozen=True)
class Conjecture:
    """A verified or refuted conjecture with scoring metadata."""

    statement: str
    category: str
    status: str  # "CONFIRMED" | "REFUTED"
    score: float
    complexity: int
    train_passed: int
    holdout_passed: int
    holdout_total: int
    counterexample_n: Optional[int] = None
    counterexample_value: Optional[int] = None
    detail: str = ""

    def format_line(self) -> str:
        badge = "[CONFIRMED]" if self.status == "CONFIRMED" else "[REFUTED]  "
        if self.status == "CONFIRMED":
            evidence = f"holdout {self.holdout_passed}/{self.holdout_total}"
        else:
            evidence = f"refuted at n={self.counterexample_n} (value={self.counterexample_value})"
        return f"{badge} (score {self.score:5.1f} | {self.category:<14}) {self.statement}  [{evidence}]"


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

    confirmed = counterexample_n is None
    detail = candidate.detail
    if confirmed:
        # Occam's razor: high accuracy + holdout evidence + low complexity
        holdout_bonus = min(30.0, holdout_total * 2.5)
        parsimony = max(0.0, 20.0 - candidate.complexity * 1.5)
        category_bonus = {
            "multiplicative": 22.0,
            "additive": 22.0,
            "divisibility": 21.0,
            "prime_law": 21.0,
            "polynomial": 20.0,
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
    else:
        frac = (train_passed + holdout_passed) / max(1, total)
        score = round(frac * 25.0, 1)

    return Conjecture(
        statement=candidate.statement,
        category=candidate.category,
        status="CONFIRMED" if confirmed else "REFUTED",
        score=score,
        complexity=candidate.complexity,
        train_passed=train_passed,
        holdout_passed=holdout_passed,
        holdout_total=holdout_total,
        counterexample_n=counterexample_n,
        counterexample_value=counterexample_val,
        detail=detail,
    )
