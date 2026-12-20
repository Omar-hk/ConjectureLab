"""Symbolic expression formatting and complexity utilities."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Sequence


def format_fraction(val: Fraction) -> str:
    """Format a Fraction cleanly as an integer or reduced fraction."""
    if val.denominator == 1:
        return str(val.numerator)
    return f"{val.numerator}/{val.denominator}"


def format_polynomial(coeffs: Sequence[Fraction], var: str = "n") -> str:
    """Format coefficients [c0, c1, c2, ...] into a readable polynomial string.

    Represents c0 + c1*n + c2*n^2 + ... in descending degree order.
    """
    terms: List[str] = []
    for power in range(len(coeffs) - 1, -1, -1):
        c = coeffs[power]
        if c == 0:
            continue
        sign = "-" if c < 0 else "+"
        abs_c = abs(c)

        if power == 0:
            body = format_fraction(abs_c)
        elif power == 1:
            if abs_c == 1:
                body = var
            elif abs_c.denominator == 1:
                body = f"{abs_c.numerator}*{var}"
            else:
                body = f"({format_fraction(abs_c)})*{var}"
        else:
            if abs_c == 1:
                body = f"{var}^{power}"
            elif abs_c.denominator == 1:
                body = f"{abs_c.numerator}*{var}^{power}"
            else:
                body = f"({format_fraction(abs_c)})*{var}^{power}"

        if not terms:
            terms.append(f"-{body}" if sign == "-" else body)
        else:
            terms.append(f" {sign} {body}")

    return "".join(terms) if terms else "0"


def eval_polynomial(coeffs: Sequence[Fraction], n: int) -> Fraction:
    """Evaluate polynomial with ascending coeffs [c0, c1, ...] at integer n."""
    result = Fraction(0)
    power = Fraction(1)
    fn = Fraction(n)
    for c in coeffs:
        result += c * power
        power *= fn
    return result


def polynomial_complexity(coeffs: Sequence[Fraction]) -> int:
    """Score polynomial complexity based on degree, nonzero terms, and coeff size."""
    score = 0
    for power, c in enumerate(coeffs):
        if c == 0:
            continue
        score += 1 + power
        score += (abs(c.numerator) > 10) + (c.denominator > 1)
    return max(score, 1)


@dataclass(frozen=True)
class LinearCombo:
    """Represents a linear combination sum(coeff_i * term_i) + offset."""

    terms: Dict[str, Fraction]
    offset: Fraction = Fraction(0)

    def format(self) -> str:
        parts: List[str] = []
        for name, c in self.terms.items():
            if c == 0:
                continue
            sign = "-" if c < 0 else "+"
            abs_c = abs(c)
            if abs_c == 1:
                body = name
            elif abs_c.denominator == 1:
                body = f"{abs_c.numerator}*{name}"
            else:
                body = f"({format_fraction(abs_c)})*{name}"
            if not parts:
                parts.append(f"-{body}" if sign == "-" else body)
            else:
                parts.append(f" {sign} {body}")
        if self.offset != 0 or not parts:
            sign = "-" if self.offset < 0 else "+"
            body = format_fraction(abs(self.offset))
            if not parts:
                parts.append(f"-{body}" if sign == "-" else body)
            else:
                parts.append(f" {sign} {body}")
        return "".join(parts)
