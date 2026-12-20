"""Unit tests for the number-theory & custom-sequence ConjectureEngine."""

from __future__ import annotations

import unittest

from conjecture_lab.engine import ConjectureEngine
from conjecture_lab.number_theory import filter_sequence_by_domain
from conjecture_lab.sequences import BUILTIN_SEQUENCES, get_sequence, parse_sequence


class TestConjectureLab(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = ConjectureEngine(train_ratio=0.6)

    def test_builtins_are_number_theory_only(self) -> None:
        removed = {
            "fibonacci",
            "lucas",
            "triangular",
            "squares",
            "cubes",
            "pentagonal",
            "powers2",
            "factorial",
            "catalan",
        }
        self.assertFalse(removed & set(BUILTIN_SEQUENCES))
        self.assertIn("totient", BUILTIN_SEQUENCES)
        self.assertIn("mobius", BUILTIN_SEQUENCES)
        self.assertIn("carmichael", BUILTIN_SEQUENCES)

    def test_totient_discovers_multiplicative_prime_and_eventual_even(self) -> None:
        seq, start_idx = get_sequence("totient", 30)
        report = self.engine.analyze(seq, name="totient", start_idx=start_idx)
        stmts = [c.statement for c in report.verified]
        self.assertTrue(any("gcd(m,n)=1 (n <= 30)" in s for s in stmts))
        self.assertIn("totient(p) = p - 1 (verified for primes p <= 29)", stmts)
        self.assertIn("2 divides totient(n) (n = 3..30)", stmts)
        self.assertTrue(all(c.status == "VERIFIED" for c in report.verified))
        self.assertFalse(any("for all primes" in s or "for all n" in s for s in stmts))

    def test_totient_on_primes_domain_discovers_n_minus_1(self) -> None:
        seq, start_idx = get_sequence("totient", 40)
        vals, idxs = filter_sequence_by_domain(seq, start_idx, "primes")
        report = self.engine.analyze(vals, name="phi[primes]", start_idx=idxs[0], indices=idxs)
        stmts = [c.statement for c in report.verified]
        self.assertIn("phi[primes](n) = n - 1", stmts)

    def test_divisors_discovers_square_parity_and_prime_law(self) -> None:
        seq, start_idx = get_sequence("divisors", 36)
        report = self.engine.analyze(seq, name="d", start_idx=start_idx)
        stmts = [c.statement for c in report.verified]
        self.assertTrue(any("gcd(m,n)=1 (n <= 36)" in s for s in stmts))
        self.assertIn("d(p) = 2 (verified for primes p <= 31)", stmts)
        self.assertIn("d(n) is odd iff n is a perfect square (n <= 36)", stmts)

    def test_omega_and_big_omega_additivity(self) -> None:
        seq_w, start_w = get_sequence("omega", 30)
        rep_w = self.engine.analyze(seq_w, name="omega", start_idx=start_w)
        self.assertTrue(any("gcd(m,n)=1 (n <= 30)" in c.statement and c.category == "additive" for c in rep_w.verified))

        seq_W, start_W = get_sequence("big_omega", 30)
        rep_W = self.engine.analyze(seq_W, name="Omega", start_idx=start_W)
        self.assertTrue(any("completely additive" in c.statement for c in rep_W.verified))

    def test_primes_eventual_odd_congruence(self) -> None:
        seq, start_idx = get_sequence("primes", 25)
        report = self.engine.analyze(seq, name="p", start_idx=start_idx)
        stmts = [c.statement for c in report.verified]
        self.assertIn("p(n) == 1 (mod 2) (n = 2..25)", stmts)

    def test_custom_fibonacci_recurrence_ogf_and_prediction(self) -> None:
        fib = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233]
        report = self.engine.analyze(fib, name="F", start_idx=0)
        rec = next((c for c in report.verified if c.category == "recurrence"), None)
        ogf = next((c for c in report.verified if c.category == "generating_fn"), None)
        self.assertIsNotNone(rec)
        self.assertEqual(rec.statement, "F(n) = F(n-1) + F(n-2)")
        self.assertEqual(rec.predicted_next, ["377", "610", "987"])
        self.assertIsNotNone(ogf)
        self.assertEqual(ogf.statement, "G(x) = x / (1 - x - x^2)")

    def test_leading_zeros_shifted_window_recurrence(self) -> None:
        seq = [0, 0, 1, 2, 4, 8, 16, 32, 64, 128, 256]
        report = self.engine.analyze(seq, name="z", start_idx=0)
        rec = next((c for c in report.verified if c.category == "recurrence"), None)
        self.assertIsNotNone(rec)
        self.assertEqual(rec.statement, "z(n) = 2*z(n-1)")

    def test_custom_mersenne_affine_and_shifted_exponential(self) -> None:
        mersenne = [(1 << n) - 1 for n in range(14)]
        report = self.engine.analyze(mersenne, name="M", start_idx=0)
        stmts = [c.statement for c in report.verified]
        self.assertIn("M(n) = 2^n - 1", stmts)
        self.assertIn("M(n) = 2*M(n-1) + 1", stmts)
        self.assertTrue(any(c.category == "generating_fn" for c in report.verified))

    def test_custom_polynomial_exponential_fit(self) -> None:
        seq = [n * (2 ** n) for n in range(14)]
        report = self.engine.analyze(seq, name="g", start_idx=0)
        exp = [c for c in report.verified if c.category == "exponential"]
        self.assertTrue(exp)
        self.assertEqual(exp[0].statement, "g(n) = n*2^n")
        self.assertEqual(exp[0].predicted_next[0], str(14 * (2 ** 14)))

    def test_custom_factorial_fit(self) -> None:
        import math

        seq = [math.factorial(n) for n in range(12)]
        report = self.engine.analyze(seq, name="fact", start_idx=0)
        fact = [c for c in report.verified if c.category == "factorial"]
        self.assertTrue(fact)
        self.assertEqual(fact[0].statement, "fact(n) = n!")

    def test_carmichael_divides_totient(self) -> None:
        lam, start_l = get_sequence("carmichael", 24)
        phi, start_p = get_sequence("totient", 24)
        report = self.engine.compare(lam, "carmichael", phi, "totient", start_idx=start_l, start_idx_b=start_p)
        stmts = [c.statement for c in report.verified]
        self.assertIn("carmichael(n) divides totient(n) (n = 1..24)", stmts)
        self.assertIn("carmichael(n) <= totient(n) (n = 1..24)", stmts)

    def test_compare_aligns_mismatched_start_indices(self) -> None:
        seq_id, start_id = get_sequence("id", 15)
        seq_sigma, start_sigma = get_sequence("sigma", 15)
        report = self.engine.compare(
            seq_id,
            "id",
            seq_sigma,
            "sigma",
            start_idx=start_id,
            start_idx_b=start_sigma,
        )
        self.assertEqual(report.start_index, 1)
        self.assertIn("id(n) <= sigma(n) (n = 1..15)", [c.statement for c in report.verified])

        a = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        b = [2, 4, 6, 8, 10, 12, 14, 16, 18]
        aligned = self.engine.compare(a, "a", b, "b", start_idx=0, start_idx_b=1)
        self.assertEqual(aligned.start_index, 1)
        self.assertIn("b(n) = 2*a(n)", [c.statement for c in aligned.verified])

    def test_compare_refuted_detail_includes_both_values(self) -> None:
        a = [0, 1, 2, 3, 4, 5, 10, 12, 14, 16]
        b = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18]
        report = self.engine.compare(a, "a", b, "b", start_idx=0, include_refuted=True)
        refuted = [c for c in report.refuted if c.category == "cross_identity"]
        self.assertTrue(refuted)
        self.assertIn("a(6)=10", refuted[0].detail)
        self.assertIn("b(6)=12", refuted[0].detail)

    def test_compare_formats_fractional_slope_with_parens(self) -> None:
        a = [2 * i for i in range(12)]
        b = [i for i in range(12)]
        report = self.engine.compare(a, "a", b, "b", start_idx=0)
        stmts = [c.statement for c in report.verified]
        self.assertIn("b(n) = (1/2)*a(n)", stmts)

    def test_modular_deduplicates_implied_constant_congruences(self) -> None:
        seq = [12 * i for i in range(1, 25)]
        report = self.engine.analyze(seq, name="m", start_idx=1)
        mod_stmts = [c.statement for c in report.verified if c.category == "congruence"]
        self.assertEqual(mod_stmts, ["12 divides m(n) (n = 1..24)"])

    def test_parse_sequence(self) -> None:
        self.assertEqual(parse_sequence("1, 3, 6, 10"), [1, 3, 6, 10])
        self.assertEqual(parse_sequence("2 4 8 16"), [2, 4, 8, 16])

    def test_refutes_false_pattern_on_holdout(self) -> None:
        tricky = [0, 1, 4, 9, 16, 25, 37, 49, 64, 81]
        report = self.engine.analyze(tricky, name="a", start_idx=0, include_refuted=True)
        polys = [c for c in report.conjectures if c.category == "polynomial"]
        self.assertTrue(polys)
        self.assertEqual(polys[0].status, "REFUTED")
        self.assertEqual(polys[0].counterexample_n, 6)

    def test_zero_holdout_caps_score(self) -> None:
        report = self.engine.analyze([1, 2, 3, 4], name="s", start_idx=0)
        self.assertTrue(report.verified)
        for c in report.verified:
            self.assertEqual(c.holdout_total, 0)
            self.assertLessEqual(c.score, 45.0)
            self.assertIn("no holdout verification", c.detail)


if __name__ == "__main__":
    unittest.main()
