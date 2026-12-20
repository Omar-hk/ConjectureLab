# ConjectureLab — What It Is and Why Use It

## What Is ConjectureLab?

**ConjectureLab** is a lightweight, zero-dependency **automated number-theory discovery engine and modular arithmetic lab** written in pure Python (`fractions.Fraction` exact arithmetic) with both a local **Web UI** and a **CLI / Python API**.

Given a built-in arithmetic function (such as Euler's totient $\varphi(n)$, sum of divisors $\sigma(n)$, divisor count $d(n)$, Möbius $\mu(n)$, Carmichael $\lambda(n)$, primes $p_n$) or any custom integer sequence you supply, ConjectureLab automatically:

1. **Hypothesizes** structural number-theory laws — multiplicativity, additivity, prime-argument formulas, parity characterizations, exact and eventual modular congruences, residue periods, exact polynomials over domain indices, pairwise divisibility, affine identities, and pointwise bounds.
2. **Tests and tries to refute** every hypothesis on held-out terms, surfacing exact counterexamples when a pattern fails.
3. **Ranks** surviving conjectures using an Occam's-razor score balancing holdout evidence and simplicity.

In addition, the **Number Theory Lab** provides interactive calculators for:
- **Multiplicativity, additivity, parity, and prime-value scanning** with explicit counterexample pairs `(m, n)`.
- **Dirichlet convolution** $(f * g)(n) = \sum_{d \mid n} f(d) g(n/d)$ with automatic matching against built-in arithmetic functions.
- **Modular arithmetic** — quadratic residues, Legendre symbols $\left(\frac{a}{p}\right)$, Euler's criterion, Wilson's theorem, Fermat's Little Theorem, and smallest Fermat pseudoprime search.
- **Chinese Remainder Theorem (CRT)** solving, including non-coprime moduli with consistency checking and step-by-step derivation.

---

## Why Use It?

### 1. Turn Raw Tables into Testable Hypotheses
In number theory, patterns are easy to miss by eye once you go past $n = 10$ — especially eventual congruences ($2 \mid \varphi(n)$ for $n \ge 3$), parity rules ($d(n)$ is odd iff $n$ is a perfect square), or divisibility relations ($\lambda(n) \mid \varphi(n)$). ConjectureLab scans these automatically in milliseconds.

### 2. Falsify Before You Try to Prove
Nothing wastes time faster than trying to prove a false conjecture. ConjectureLab separates **discovery** (training prefix) from **verification** (holdout suffix) and immediately flags counterexamples — for instance, showing that $\varphi(n)$ is multiplicative but **not** completely multiplicative (counterexample $(m, n) = (2, 2)$), or exposing the smallest Fermat pseudoprime to base $2$ ($341$).

### 3. Exact Arithmetic, Zero Approximation Drift
Because ConjectureLab uses Python arbitrary-precision integers and `fractions.Fraction`, polynomial fitting and affine comparisons never suffer from floating-point rounding errors. An equality either holds *exactly* or is refuted.

### 4. Domain-Aware Exploration
Many arithmetic functions look erratic on all integers but become remarkably simple on subsets. Filtering by `primes`, `composites`, `squarefree`, `squares`, `odd`, or `even` preserves the **true domain indices** $n$, letting ConjectureLab discover laws like $\varphi(p) = p - 1$ directly from data.

### 5. Zero Dependencies, Local and Hackable
The entire project runs with a standard Python installation — no `pip install`, no database, no external APIs, and no telemetry. The codebase is small enough to read in one sitting and easy to extend with new arithmetic functions or conjecture templates.

---

## Who Is It For?

- **Students learning elementary & analytic number theory** who want hands-on intuition for $\varphi, \sigma, d, \mu, \lambda, \omega, \Omega$, Dirichlet convolution, quadratic residues, and CRT.
- **Problem solvers & math/CS competitors** exploring unknown sequences or sanity-checking divisibility/congruence hypotheses before writing proofs.
- **Educators** who want instant, visual demonstrations of theorems *and* counterexamples (e.g., why Fermat's converse fails at $341$, or why $\omega$ is additive while $\Omega$ is completely additive).
- **Researchers / hobbyists** doing quick first-pass empirical screening on custom integer sequences before moving to heavier systems like SageMath or PARI/GP.

---

## What ConjectureLab Is *Not*

- **Not a proof assistant.** A status of `VERIFIED` means *no counterexample appeared inside the tested finite window* (e.g., $n \le 30$). It is an experimental conjecture to guide a proof, never a formal proof itself.
- **Not a heavy CAS.** If you need elliptic curves, algebraic number fields, symbolic integration, or large-scale sieving past $10^7$, use PARI/GP, SageMath, or SymPy.
- **Bounded search space.** It checks polynomial degrees up to 6, constant/eventual congruences and short residue cycles for moduli `{2, 3, 4, 5, 6, 8, 9, 10, 12}`, linear & affine recurrences with rational generating-function hints, exponential / shifted-exponential / polynomial-exponential / factorial fits, classic prime-value templates, classic parity rules, multiplicativity/additivity, and pairwise linear/divisibility/order relations. Patterns outside this space (e.g., asymptotic growth like $\pi(n) \sim n / \ln n$) will not be emitted.

See [MANUAL.md](MANUAL.md) for step-by-step usage instructions.
