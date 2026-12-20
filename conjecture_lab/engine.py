"""High-level orchestrator for automated conjecture discovery."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace
from typing import Dict, List, Sequence

from .discoverers import (
    discover_arithmetic_laws,
    discover_growth_models,
    discover_linear_recurrence,
    discover_modular_patterns,
    discover_pair_relations,
    discover_polynomial,
)
from .verifier import Conjecture, verify_conjecture


@dataclass
class DiscoveryReport:
    """Structured discovery results for a sequence or pair of sequences."""

    target: str
    start_index: int
    total_terms: int
    train_terms: int
    preview: List[int]
    conjectures: List[Conjecture]

    @property
    def confirmed(self) -> List[Conjecture]:
        return [c for c in self.conjectures if c.status == "VERIFIED"]

    @property
    def verified(self) -> List[Conjecture]:
        return self.confirmed

    @property
    def refuted(self) -> List[Conjecture]:
        return [c for c in self.conjectures if c.status == "REFUTED"]

    def to_text(self) -> str:
        lines = [
            f"=== Conjecture Discovery: {self.target} ===",
            f"Terms: {self.total_terms} (train={self.train_terms}, holdout={self.total_terms - self.train_terms})",
            f"Sample: {self.preview}",
        ]
        if not self.conjectures:
            lines.append("  No conjectures discovered within current search space.")
            return "\n".join(lines)
        for c in self.conjectures:
            lines.append("  " + c.format_line())
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, object]:
        return {
            "target": self.target,
            "start_index": self.start_index,
            "total_terms": self.total_terms,
            "train_terms": self.train_terms,
            "preview": self.preview,
            "conjectures": [asdict(c) for c in self.conjectures],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


class ConjectureEngine:
    """Runs pattern discoverers, deduplicates, verifies, and ranks conjectures."""

    def __init__(self, train_ratio: float = 0.6) -> None:
        if not (0.3 <= train_ratio <= 0.9):
            raise ValueError("train_ratio must be between 0.3 and 0.9")
        self.train_ratio = train_ratio

    def _train_len(self, total: int) -> int:
        if total <= 4:
            return total
        t = int(round(total * self.train_ratio))
        return max(4, min(total - 2, t))

    def analyze(
        self,
        seq: Sequence[int],
        name: str = "f",
        start_idx: int = 1,
        include_refuted: bool = False,
        indices: Sequence[int] | None = None,
    ) -> DiscoveryReport:
        """Discover and verify number-theory conjectures for an arithmetic sequence."""
        full = list(seq)
        idx_list = list(indices) if indices is not None else [start_idx + i for i in range(len(full))]
        train_len = self._train_len(len(full))

        raw_candidates = []
        raw_candidates.extend(discover_polynomial(full, name, start_idx, train_len, indices=idx_list))
        raw_candidates.extend(discover_growth_models(full, name, start_idx, train_len, indices=idx_list))
        raw_candidates.extend(discover_linear_recurrence(full, name, start_idx, train_len, indices=idx_list))
        raw_candidates.extend(discover_arithmetic_laws(full, name, start_idx, train_len, indices=idx_list))
        raw_candidates.extend(discover_modular_patterns(full, name, start_idx, train_len, indices=idx_list))

        seen = set()
        results: List[Conjecture] = []
        for cand in raw_candidates:
            if cand.statement in seen:
                continue
            seen.add(cand.statement)
            verified = verify_conjecture(cand, full, start_idx, train_len, indices=idx_list)
            if include_refuted or verified.status == "VERIFIED":
                results.append(verified)

        results.sort(key=lambda c: (c.status != "VERIFIED", -c.score, c.complexity))
        return DiscoveryReport(
            target=name,
            start_index=idx_list[0] if idx_list else start_idx,
            total_terms=len(full),
            train_terms=train_len,
            preview=full[:10],
            conjectures=results,
        )

    def compare(
        self,
        seq_a: Sequence[int],
        name_a: str,
        seq_b: Sequence[int],
        name_b: str,
        start_idx: int = 0,
        start_idx_b: int | None = None,
        include_refuted: bool = False,
    ) -> DiscoveryReport:
        """Discover exact relations and pointwise bounds between two sequences."""
        start_b = start_idx if start_idx_b is None else start_idx_b
        common_start = max(start_idx, start_b)
        off_a = common_start - start_idx
        off_b = common_start - start_b
        n = min(len(seq_a) - off_a, len(seq_b) - off_b)
        if n <= 0:
            raise ValueError(
                f"Sequences '{name_a}' and '{name_b}' have no overlapping index range."
            )
        a = list(seq_a[off_a : off_a + n])
        b = list(seq_b[off_b : off_b + n])
        train_len = self._train_len(n)

        raw = discover_pair_relations(a, name_a, b, name_b, common_start, train_len)
        results: List[Conjecture] = []
        for cand in raw:
            verified = verify_conjecture(cand, b, common_start, train_len)
            if verified.status == "REFUTED" and verified.counterexample_n is not None:
                ce_idx = verified.counterexample_n - common_start
                if 0 <= ce_idx < n:
                    detail = (
                        f"{verified.detail} ({name_a}({verified.counterexample_n})={a[ce_idx]}, "
                        f"{name_b}({verified.counterexample_n})={b[ce_idx]})"
                    ).strip()
                    verified = replace(verified, detail=detail)
            if include_refuted or verified.status == "VERIFIED":
                results.append(verified)

        results.sort(key=lambda c: (c.status != "VERIFIED", -c.score, c.complexity))
        return DiscoveryReport(
            target=f"{name_a} vs {name_b}",
            start_index=common_start,
            total_terms=n,
            train_terms=train_len,
            preview=b[:10],
            conjectures=results,
        )
