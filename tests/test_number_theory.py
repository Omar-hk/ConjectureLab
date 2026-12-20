"""Unit tests for the number theory module."""

from __future__ import annotations

import unittest

from conjecture_lab.number_theory import (
    analyze_multiplicativity,
    analyze_modular_lab,
    dirichlet_convolution,
    filter_sequence_by_domain,
    legendre_symbol,
    solve_crt,
)
from conjecture_lab.sequences import get_sequence


class TestNumberTheory(unittest.TestCase):
    def test_totient_is_multiplicative_not_complete(self) -> None:
        res = analyze_multiplicativity("totient", max_n=30)
        props = {p["label"]: p["holds"] for p in res["properties"]}
        self.assertTrue(props["Multiplicative"])
        self.assertFalse(props["Completely Multiplicative"])

    def test_omega_is_additive(self) -> None:
        res = analyze_multiplicativity("omega", max_n=30)
        props = {p["label"]: p["holds"] for p in res["properties"]}
        self.assertTrue(props["Additive"])
        self.assertFalse(props["Completely Additive"])

    def test_divisors_odd_iff_square(self) -> None:
        res = analyze_multiplicativity("divisors", max_n=36)
        joined = " ".join(res["findings"])
        self.assertIn("perfect square", joined)

    def test_dirichlet_identities(self) -> None:
        self.assertIn("totient * one = id", dirichlet_convolution("totient", "one", 20)["matches"])
        self.assertIn("mobius * one = epsilon", dirichlet_convolution("mobius", "one", 20)["matches"])
        self.assertIn("one * one = divisors", dirichlet_convolution("one", "one", 20)["matches"])

    def test_legendre_and_modular_lab(self) -> None:
        self.assertEqual(legendre_symbol(4, 7), 1)
        self.assertEqual(legendre_symbol(3, 7), -1)
        lab = analyze_modular_lab(prime_p=11, base_a=2)
        self.assertEqual(lab["quadratic_residues"], [1, 3, 4, 5, 9])
        self.assertTrue(all(t["holds"] for t in lab["theorems"]))
        self.assertEqual(lab["smallest_pseudoprime"], 341)

    def test_crt_solver(self) -> None:
        res = solve_crt([(2, 3), (3, 5), (2, 7)])
        self.assertTrue(res["solvable"])
        self.assertEqual(res["solution"], 23)
        self.assertEqual(res["modulus"], 105)

    def test_domain_filter_primes(self) -> None:
        seq, start_idx = get_sequence("totient", 12)
        vals, idxs = filter_sequence_by_domain(seq, start_idx, "primes")
        self.assertEqual(idxs, [2, 3, 5, 7, 11])
        self.assertEqual(vals, [1, 2, 4, 6, 10])

    def test_prime_findings_reported_even_when_all_odd(self) -> None:
        one_res = analyze_multiplicativity("one", max_n=20)
        self.assertTrue(any("one(p) = 1" in f for f in one_res["findings"]))
        id_res = analyze_multiplicativity("id", max_n=20)
        self.assertTrue(any("id(p) = p" in f for f in id_res["findings"]))
        spf_res = analyze_multiplicativity("spf", max_n=20)
        self.assertTrue(any("spf(p) = p" in f for f in spf_res["findings"]))
        sig2_res = analyze_multiplicativity("sigma2", max_n=20)
        self.assertTrue(any("sigma2(p) = p^2 + 1" in f for f in sig2_res["findings"]))

    def test_modular_lab_rejects_huge_prime_and_handles_larger_valid_prime(self) -> None:
        with self.assertRaises(ValueError):
            analyze_modular_lab(prime_p=100003, base_a=2)
        lab = analyze_modular_lab(prime_p=101, base_a=2)
        self.assertTrue(all(t["holds"] for t in lab["theorems"]))

    def test_crt_non_coprime_and_inconsistent(self) -> None:
        ok = solve_crt([(2, 6), (5, 9)])
        self.assertTrue(ok["solvable"])
        self.assertEqual(ok["solution"], 14)
        self.assertEqual(ok["modulus"], 18)
        bad = solve_crt([(1, 4), (2, 6)])
        self.assertFalse(bad["solvable"])


if __name__ == "__main__":
    unittest.main()
