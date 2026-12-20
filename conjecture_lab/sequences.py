"""Built-in mathematical sequences and sequence parsing utilities."""

from __future__ import annotations

import math
from typing import Callable, Dict, List, Tuple


SequenceFn = Callable[[int], int]


def is_prime(n: int) -> bool:
    """Return True if integer n is prime."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = math.isqrt(n)
    for d in range(3, limit + 1, 2):
        if n % d == 0:
            return False
    return True


def _primes(count: int) -> List[int]:
    if count <= 0:
        return []
    result: List[int] = []
    candidate = 2
    while len(result) < count:
        is_p = True
        limit = math.isqrt(candidate)
        for p in result:
            if p > limit:
                break
            if candidate % p == 0:
                is_p = False
                break
        if is_p:
            result.append(candidate)
        candidate += 1 if candidate == 2 else 2
    return result


def _prime_factors(n: int) -> Dict[int, int]:
    factors: Dict[int, int] = {}
    x = n
    p = 2
    while p * p <= x:
        while x % p == 0:
            factors[p] = factors.get(p, 0) + 1
            x //= p
        p += 1 if p == 2 else 2
    if x > 1:
        factors[x] = factors.get(x, 0) + 1
    return factors


def _divisor_count(n: int) -> int:
    if n <= 0:
        return 0
    total = 0
    limit = math.isqrt(n)
    for d in range(1, limit + 1):
        if n % d == 0:
            total += 1 if d * d == n else 2
    return total


def _divisor_sum(n: int, power: int = 1) -> int:
    if n <= 0:
        return 0
    total = 0
    limit = math.isqrt(n)
    for d in range(1, limit + 1):
        if n % d == 0:
            if d * d == n:
                total += d ** power
            else:
                q = n // d
                total += (d ** power) + (q ** power)
    return total


def _totient(n: int) -> int:
    if n <= 0:
        return 0
    result = n
    for p in _prime_factors(n):
        result -= result // p
    return result


def _mobius(n: int) -> int:
    if n == 1:
        return 1
    factors = _prime_factors(n)
    if any(exp > 1 for exp in factors.values()):
        return 0
    return -1 if len(factors) % 2 == 1 else 1


def _liouville(n: int) -> int:
    if n <= 0:
        return 0
    total_exp = sum(_prime_factors(n).values())
    return -1 if total_exp % 2 == 1 else 1


def _omega(n: int) -> int:
    return len(_prime_factors(n))


def _big_omega(n: int) -> int:
    return sum(_prime_factors(n).values())


def _carmichael(n: int) -> int:
    if n <= 0:
        return 0
    if n == 1:
        return 1
    factors = _prime_factors(n)
    result = 1
    for p, e in factors.items():
        if p == 2 and e >= 3:
            lam_pe = 1 << (e - 2)
        else:
            lam_pe = (p - 1) * (p ** (e - 1))
        result = math.lcm(result, lam_pe)
    return result


def _collatz_steps(n: int) -> int:
    if n <= 1:
        return 0
    steps = 0
    x = n
    while x != 1:
        x = x // 2 if x % 2 == 0 else 3 * x + 1
        steps += 1
    return steps


def _divisors(count: int) -> List[int]:
    return [_divisor_count(n) for n in range(1, count + 1)]


def _sigma(count: int) -> List[int]:
    return [_divisor_sum(n, 1) for n in range(1, count + 1)]


def _sigma2(count: int) -> List[int]:
    return [_divisor_sum(n, 2) for n in range(1, count + 1)]


def _phi(count: int) -> List[int]:
    return [_totient(n) for n in range(1, count + 1)]


def _mobius_seq(count: int) -> List[int]:
    return [_mobius(n) for n in range(1, count + 1)]


def _liouville_seq(count: int) -> List[int]:
    return [_liouville(n) for n in range(1, count + 1)]


def _omega_seq(count: int) -> List[int]:
    return [_omega(n) for n in range(1, count + 1)]


def _big_omega_seq(count: int) -> List[int]:
    return [_big_omega(n) for n in range(1, count + 1)]


def _carmichael_seq(count: int) -> List[int]:
    return [_carmichael(n) for n in range(1, count + 1)]


def _prime_pi(count: int) -> List[int]:
    pi = 0
    out: List[int] = []
    for n in range(1, count + 1):
        if is_prime(n):
            pi += 1
        out.append(pi)
    return out


def _prime_gaps(count: int) -> List[int]:
    ps = _primes(count + 1)
    return [ps[i + 1] - ps[i] for i in range(count)]


def _spf_seq(count: int) -> List[int]:
    out: List[int] = []
    for n in range(1, count + 1):
        if n == 1:
            out.append(1)
        else:
            out.append(min(_prime_factors(n)))
    return out


def _lpf_seq(count: int) -> List[int]:
    out: List[int] = []
    for n in range(1, count + 1):
        if n == 1:
            out.append(1)
        else:
            out.append(max(_prime_factors(n)))
    return out


def _fermat_seq(count: int) -> List[int]:
    # Cap safely so huge Fermat numbers don't stall rendering
    return [(1 << (1 << min(n, 7))) + 1 for n in range(count)]


def _id_seq(count: int) -> List[int]:
    return list(range(1, count + 1))


def _one_seq(count: int) -> List[int]:
    return [1] * count


def _epsilon_seq(count: int) -> List[int]:
    return [1 if n == 1 else 0 for n in range(1, count + 1)]


def _collatz(count: int) -> List[int]:
    return [_collatz_steps(n) for n in range(1, count + 1)]


BUILTIN_SEQUENCES: Dict[str, Tuple[SequenceFn, int, str]] = {
    "primes": (_primes, 1, "Prime numbers: p(n) = 2, 3, 5, 7, 11, ..."),
    "prime_pi": (_prime_pi, 1, "Prime-counting function pi(n)"),
    "prime_gaps": (_prime_gaps, 1, "Prime gaps: p(n+1) - p(n)"),
    "divisors": (_divisors, 1, "Number of positive divisors d(n)"),
    "sigma": (_sigma, 1, "Sum of positive divisors sigma(n)"),
    "sigma2": (_sigma2, 1, "Sum of squares of divisors sigma_2(n)"),
    "totient": (_phi, 1, "Euler's totient function phi(n)"),
    "mobius": (_mobius_seq, 1, "Mobius function mu(n)"),
    "liouville": (_liouville_seq, 1, "Liouville function lambda(n)"),
    "omega": (_omega_seq, 1, "Distinct prime factors omega(n)"),
    "big_omega": (_big_omega_seq, 1, "Total prime factors with multiplicity Omega(n)"),
    "carmichael": (_carmichael_seq, 1, "Carmichael function lambda(n)"),
    "spf": (_spf_seq, 1, "Smallest prime factor of n"),
    "lpf": (_lpf_seq, 1, "Largest prime factor of n"),
    "fermat": (_fermat_seq, 0, "Fermat numbers: 2^(2^n) + 1 (capped at n=7)"),
    "id": (_id_seq, 1, "Identity arithmetic function id(n) = n"),
    "one": (_one_seq, 1, "Constant arithmetic function 1(n) = 1"),
    "epsilon": (_epsilon_seq, 1, "Dirichlet unit epsilon(n) = [n = 1]"),
    "collatz": (_collatz, 1, "Collatz stopping time to reach 1"),
}


def get_sequence(name: str, length: int) -> Tuple[List[int], int]:
    """Return (values, start_index) for a built-in sequence."""
    key = name.lower().strip()
    if key not in BUILTIN_SEQUENCES:
        available = ", ".join(sorted(BUILTIN_SEQUENCES))
        raise ValueError(f"Unknown sequence '{name}'. Available: {available}")
    fn, start_idx, _ = BUILTIN_SEQUENCES[key]
    return fn(length), start_idx


def parse_sequence(raw: str) -> List[int]:
    """Parse a comma- or whitespace-separated list of integers."""
    tokens = raw.replace(",", " ").split()
    if not tokens:
        raise ValueError("Sequence cannot be empty.")
    try:
        return [int(t) for t in tokens]
    except ValueError as exc:
        raise ValueError(f"All sequence values must be integers: {exc}") from exc
