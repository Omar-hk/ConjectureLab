"""Number theory analysis utilities for ConjectureLab."""

from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .sequences import BUILTIN_SEQUENCES, get_sequence, is_prime as _is_prime


def _is_square(n: int) -> bool:
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def _is_squarefree(n: int) -> bool:
    if n <= 0:
        return False
    x = n
    d = 2
    while d * d <= x:
        if x % d == 0:
            x //= d
            if x % d == 0:
                return False
        d += 1
    return True


DOMAIN_FILTERS: Dict[str, Tuple[str, Callable[[int], bool]]] = {
    "all": ("All integers", lambda n: True),
    "primes": ("Primes only", _is_prime),
    "composites": ("Composites only", lambda n: n > 3 and not _is_prime(n)),
    "odd": ("Odd integers", lambda n: n % 2 == 1),
    "even": ("Even integers", lambda n: n % 2 == 0),
    "squarefree": ("Squarefree integers", _is_squarefree),
    "squares": ("Perfect squares", _is_square),
}


def filter_sequence_by_domain(
    seq: Sequence[int],
    start_idx: int,
    domain: str,
) -> Tuple[List[int], List[int]]:
    """Filter (values, indices) using a named number-theory domain predicate."""
    key = (domain or "all").lower().strip()
    if key not in DOMAIN_FILTERS:
        available = ", ".join(sorted(DOMAIN_FILTERS))
        raise ValueError(f"Unknown domain '{domain}'. Available: {available}")
    _, pred = DOMAIN_FILTERS[key]
    vals: List[int] = []
    idxs: List[int] = []
    for i, v in enumerate(seq):
        n = start_idx + i
        if pred(n):
            vals.append(v)
            idxs.append(n)
    return vals, idxs


def _get_one_indexed_fn(name: str, max_n: int) -> List[int]:
    """Return 1-indexed array where index k holds f(k) for 1 <= k <= max_n."""
    key = name.lower().strip()
    if key not in BUILTIN_SEQUENCES:
        raise ValueError(f"Unknown built-in sequence '{name}'.")
    seq, start_idx = get_sequence(key, max_n + (1 if start_idx_is_zero(key) else 0))
    if start_idx == 1:
        return [0] + seq[:max_n]
    # Shift 0-indexed sequence so arr[n] = seq[n]
    return seq[: max_n + 1]


def start_idx_is_zero(name: str) -> bool:
    return BUILTIN_SEQUENCES[name.lower().strip()][1] == 0


def analyze_multiplicativity(name: str, max_n: int = 36) -> Dict[str, Any]:
    """Test multiplicativity, complete multiplicativity, additivity, and parity rules."""
    arr = _get_one_indexed_fn(name, max_n)
    limit = len(arr) - 1

    # 1. Multiplicative: f(mn) = f(m)f(n) for gcd(m, n) == 1
    mult_ok = True
    mult_ce: Optional[Dict[str, int]] = None
    mult_pairs = 0

    # 2. Completely multiplicative: f(mn) = f(m)f(n) for all m, n
    comp_mult_ok = True
    comp_mult_ce: Optional[Dict[str, int]] = None
    comp_mult_pairs = 0

    # 3. Additive: f(mn) = f(m) + f(n) for gcd(m, n) == 1
    add_ok = True
    add_ce: Optional[Dict[str, int]] = None

    # 4. Completely additive: f(mn) = f(m) + f(n) for all m, n
    comp_add_ok = True
    comp_add_ce: Optional[Dict[str, int]] = None

    for m in range(1, limit + 1):
        for n in range(m, limit // m + 1):
            prod = m * n
            coprime = math.gcd(m, n) == 1
            comp_mult_pairs += 1
            if arr[prod] != arr[m] * arr[n]:
                comp_mult_ok = False
                if comp_mult_ce is None:
                    comp_mult_ce = {"m": m, "n": n, "f_mn": arr[prod], "expected": arr[m] * arr[n]}
                if coprime:
                    mult_ok = False
                    if mult_ce is None:
                        mult_ce = {"m": m, "n": n, "f_mn": arr[prod], "expected": arr[m] * arr[n]}
            if coprime:
                mult_pairs += 1

            if arr[prod] != arr[m] + arr[n]:
                comp_add_ok = False
                if comp_add_ce is None:
                    comp_add_ce = {"m": m, "n": n, "f_mn": arr[prod], "expected": arr[m] + arr[n]}
                if coprime:
                    add_ok = False
                    if add_ce is None:
                        add_ce = {"m": m, "n": n, "f_mn": arr[prod], "expected": arr[m] + arr[n]}

    # 5. Parity characterizations over n in [1, limit]
    ns = list(range(1, limit + 1))
    odd_ns = [n for n in ns if arr[n] % 2 == 1]
    parity_findings: List[str] = []

    if len(odd_ns) == 0:
        parity_findings.append(f"{name}(n) is always even for 1 <= n <= {limit}.")
    elif len(odd_ns) == limit:
        parity_findings.append(f"{name}(n) is always odd for 1 <= n <= {limit}.")
    else:
        if odd_ns == [n for n in ns if _is_square(n)]:
            parity_findings.append(f"{name}(n) is odd iff n is a perfect square (1 <= n <= {limit}).")
        if odd_ns == [n for n in ns if _is_square(n) or (n % 2 == 0 and _is_square(n // 2))]:
            parity_findings.append(f"{name}(n) is odd iff n is a square or twice a square (1 <= n <= {limit}).")
        if odd_ns == [n for n in ns if n in (1, 2)]:
            parity_findings.append(f"{name}(n) is even for 3 <= n <= {limit} (odd only at n = 1, 2).")

    primes_in_range = [p for p in ns if _is_prime(p)]
    if primes_in_range:
        if all(arr[p] == p for p in primes_in_range):
            parity_findings.append(f"{name}(p) = p for all primes p <= {limit}.")
        if all(arr[p] == p - 1 for p in primes_in_range):
            parity_findings.append(f"{name}(p) = p - 1 for all primes p <= {limit}.")
        if all(arr[p] == p + 1 for p in primes_in_range):
            parity_findings.append(f"{name}(p) = p + 1 for all primes p <= {limit}.")
        if all(arr[p] == p * p + 1 for p in primes_in_range):
            parity_findings.append(f"{name}(p) = p^2 + 1 for all primes p <= {limit}.")
        if all(arr[p] == 2 for p in primes_in_range):
            parity_findings.append(f"{name}(p) = 2 for all primes p <= {limit}.")
        if all(arr[p] == 1 for p in primes_in_range):
            parity_findings.append(f"{name}(p) = 1 for all primes p <= {limit}.")
        if all(arr[p] == -1 for p in primes_in_range):
            parity_findings.append(f"{name}(p) = -1 for all primes p <= {limit}.")

    if not parity_findings:
        parity_findings.append(f"Odd values appear at {len(odd_ns)}/{limit} integers in [1, {limit}]: {odd_ns[:10]}.")

    return {
        "name": name,
        "max_n": limit,
        "f_of_1": arr[1],
        "preview": arr[1:17],
        "properties": [
            {
                "label": "Multiplicative",
                "rule": f"{name}(mn) = {name}(m)·{name}(n) for gcd(m, n) = 1",
                "holds": mult_ok and arr[1] == 1,
                "tested_pairs": mult_pairs,
                "counterexample": mult_ce,
            },
            {
                "label": "Completely Multiplicative",
                "rule": f"{name}(mn) = {name}(m)·{name}(n) for all m, n",
                "holds": comp_mult_ok and arr[1] == 1,
                "tested_pairs": comp_mult_pairs,
                "counterexample": comp_mult_ce,
            },
            {
                "label": "Additive",
                "rule": f"{name}(mn) = {name}(m) + {name}(n) for gcd(m, n) = 1",
                "holds": add_ok and arr[1] == 0,
                "tested_pairs": mult_pairs,
                "counterexample": add_ce,
            },
            {
                "label": "Completely Additive",
                "rule": f"{name}(mn) = {name}(m) + {name}(n) for all m, n",
                "holds": comp_add_ok and arr[1] == 0,
                "tested_pairs": comp_mult_pairs,
                "counterexample": comp_add_ce,
            },
        ],
        "findings": parity_findings,
    }


def dirichlet_convolution(name_f: str, name_g: str, max_n: int = 24) -> Dict[str, Any]:
    """Compute (f * g)(n) = sum_{d | n} f(d) * g(n/d) and match known functions."""
    f = _get_one_indexed_fn(name_f, max_n)
    g = _get_one_indexed_fn(name_g, max_n)
    limit = min(len(f), len(g)) - 1

    conv: List[int] = [0]
    for n in range(1, limit + 1):
        total = 0
        root = math.isqrt(n)
        for d in range(1, root + 1):
            if n % d == 0:
                q = n // d
                total += f[d] * g[q]
                if d != q:
                    total += f[q] * g[d]
        conv.append(total)

    result_slice = conv[1:]
    matches: List[str] = []
    for candidate in sorted(BUILTIN_SEQUENCES):
        cand_arr = _get_one_indexed_fn(candidate, limit)
        if cand_arr[1 : limit + 1] == result_slice:
            matches.append(f"{name_f} * {name_g} = {candidate}")

    return {
        "f": name_f,
        "g": name_g,
        "max_n": limit,
        "indices": list(range(1, limit + 1)),
        "values": result_slice,
        "matches": matches,
        "formula": f"({name_f} * {name_g})(n) = Σ_{{d|n}} {name_f}(d)·{name_g}(n/d)",
    }


def legendre_symbol(a: int, p: int) -> int:
    """Compute the Legendre symbol (a/p) for an odd prime p using Euler's criterion."""
    r = a % p
    if r == 0:
        return 0
    val = pow(r, (p - 1) // 2, p)
    return -1 if val == p - 1 else val


MAX_MODULAR_PRIME = 2000


def analyze_modular_lab(prime_p: int = 11, base_a: int = 2) -> Dict[str, Any]:
    """Build quadratic residue table, Wilson/Fermat checks, and pseudoprime hunter."""
    if prime_p < 3 or prime_p > MAX_MODULAR_PRIME or not _is_prime(prime_p):
        raise ValueError(f"p must be an odd prime between 3 and {MAX_MODULAR_PRIME} (e.g., 5, 7, 11, 13, 17, 19, 23).")

    # Quadratic residues modulo p
    residues = sorted({pow(x, 2, prime_p) for x in range(1, prime_p)})
    table = []
    for a in range(1, prime_p):
        sym = legendre_symbol(a, prime_p)
        table.append(
            {
                "a": a,
                "legendre": sym,
                "is_qr": sym == 1,
                "euler_power": pow(a, (prime_p - 1) // 2, prime_p),
            }
        )

    # Wilson's theorem check: (p-1)! == -1 (mod p), computed iteratively mod p
    wilson_rem = 1
    for k in range(2, prime_p):
        wilson_rem = (wilson_rem * k) % prime_p
    wilson_ok = wilson_rem == prime_p - 1

    # Fermat's Little Theorem check for base_a
    fermat_val = pow(base_a, prime_p - 1, prime_p)
    fermat_coprime = math.gcd(base_a, prime_p) == 1

    # Smallest composite Fermat pseudoprime to base_a (up to 10000)
    pseudoprime = None
    if base_a >= 2:
        for n in range(4, 10000):
            if not _is_prime(n) and math.gcd(base_a, n) == 1 and pow(base_a, n - 1, n) == 1:
                pseudoprime = n
                break

    return {
        "p": prime_p,
        "a": base_a,
        "quadratic_residues": residues,
        "non_residues": [x for x in range(1, prime_p) if x not in residues],
        "legendre_table": table,
        "theorems": [
            {
                "name": "Wilson's Theorem",
                "statement": f"({prime_p} - 1)! ≡ -1 (mod {prime_p})",
                "holds": wilson_ok,
                "detail": f"Remainder mod {prime_p} is {wilson_rem}",
            },
            {
                "name": "Fermat's Little Theorem",
                "statement": f"{base_a}^{prime_p - 1} ≡ 1 (mod {prime_p})",
                "holds": (fermat_val == 1) if fermat_coprime else True,
                "detail": (
                    f"{base_a} is divisible by {prime_p} (trivial case)"
                    if not fermat_coprime
                    else f"{base_a}^{prime_p - 1} mod {prime_p} = {fermat_val}"
                ),
            },
        ],
        "smallest_pseudoprime": pseudoprime,
        "carmichael_example": 561,
    }


def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x, y = _egcd(b, a % b)
    return g, y, x - (a // b) * y


def solve_crt(congruences: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
    """Solve x ≡ r_i (mod m_i) sequentially, supporting non-coprime moduli if consistent."""
    if not congruences:
        raise ValueError("Provide at least one congruence (remainder, modulus).")

    x = 0
    mod = 1
    steps: List[str] = []

    for r, m in congruences:
        if m <= 0:
            raise ValueError(f"Modulus must be positive, got {m}.")
        r_norm = r % m
        g, s, _ = _egcd(mod, m)
        if (r_norm - x) % g != 0:
            return {
                "solvable": False,
                "error": f"Inconsistent system: x ≡ {x} (mod {mod}) conflicts with x ≡ {r_norm} (mod {m}).",
                "steps": steps,
            }
        lcm = (mod // g) * m
        k = ((r_norm - x) // g * s) % (m // g)
        x = (x + mod * k) % lcm
        mod = lcm
        steps.append(f"Combine with x ≡ {r_norm} (mod {m}) → x ≡ {x} (mod {mod})")

    return {
        "solvable": True,
        "solution": x,
        "modulus": mod,
        "formatted": f"x ≡ {x} (mod {mod})",
        "steps": steps,
    }
