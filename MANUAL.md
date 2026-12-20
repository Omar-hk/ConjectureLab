# ConjectureLab User Manual

This manual covers how to install, launch, and use every feature of **ConjectureLab** via the **Web UI**, **CLI**, and **Python API**.

For conceptual background on what the tool does and why to use it, see [OVERVIEW.md](OVERVIEW.md).

---

## 1. Requirements & Quickstart

- **Python 3.9+** (uses only the Python standard library — no `pip install` needed).

Run the test suite to verify your setup:

```bash
python -m unittest discover -s tests -v
```

Launch the interactive Web UI:

```bash
python server.py
```

This starts a local HTTP server on `http://127.0.0.1:8000` and opens it in your browser. Press `Ctrl+C` in the terminal to stop it.

---

## 2. Using the Web UI

The top bar switches between three workspaces:

### A. Analyze Function
Discover laws for a single built-in arithmetic function or a custom integer sequence.

1. **Input**: Enter a built-in name (e.g., `totient`, `divisors`, `primes`) or click a pill in **Quick arithmetic functions**. You can also paste comma- or whitespace-separated integers (e.g., `1, 1, 2, 2, 4, 2, 6, 4`).
2. **Symbol name** *(optional)*: Display name used in generated conjecture statements (defaults to the built-in name, or `f` for custom input).
3. **Start index ($n_0$)** *(optional)*: Starting integer index for custom input (or override for a built-in).
4. **Domain filter**: Restrict analysis to a subset of indices while keeping true index values $n$:
   - `all`, `primes`, `composites`, `odd`, `even`, `squarefree`, `squares`.
   - Example: select `totient`, set **Domain filter** to `primes`, and click **Discover Conjectures** → discovers `totient [primes](n) = n - 1`.
5. **Terms (built-in)**: Slider from `8` to `60` (default `30`).
6. **Train / Holdout split**: Slider from `35%` to `85%` train (default `60%`). Patterns are proposed using only the training prefix and checked on the entire sequence including the holdout region.
7. **Show refuted candidates & counterexamples**: Toggle whether refuted conjectures appear in the list and on the plot.
8. **Export JSON**: Downloads the current report (values, indices, and all evaluated conjectures) as a `.json` file.

Reading the chart & cards:
- The **shaded region** marks the holdout window; red circles highlight counterexample indices.
- Each conjecture card shows its **status** (`VERIFIED` / `REFUTED`), **category** (`multiplicative`, `additive`, `prime_law`, `parity`, `polynomial`, `exponential`, `factorial`, `recurrence`, `generating_fn`, `congruence`, `modular_period`, `divisibility`, `cross_identity`, `inequality`), **Occam score** (0–100), exact formula with a **Copy** button, predicted next terms (when available), and train/holdout evidence (or counterexample).
- A permanent banner clarifies that every result is an **experimental conjecture, not proof**, and claim text reports the exact finite window tested (e.g., `p <= 29`, `n = 3..30`).
- Sequences with **0 holdout terms** (e.g., 4 custom integers) are capped at score `45.0` and labeled `(no holdout verification)`.

### B. Compare Pair
Compare two built-in functions across their **overlapping index range $n$** (even if one starts at `0` and the other at `1`).

- Select **Sequence A** and **Sequence B** (default: `carmichael` vs `totient`).
- Discovers exact affine relations (`b(n) = α*a(n) + β`), pointwise divisibility (`a(n) divides b(n)`), and pointwise inequalities (`<=`, `<`, `>=`, `>`).
- Example: `carmichael` vs `totient` finds `carmichael(n) divides totient(n)` and `carmichael(n) <= totient(n)`.

### C. Number Theory Lab
Four standalone calculators:

1. **Multiplicativity & Parity Scanner**
   - Pick any built-in function and upper bound `max_n` (`10`–`80`, default `36`).
   - Tests **Multiplicative**, **Completely Multiplicative**, **Additive**, and **Completely Additive** rules, reporting either tested pair counts or the smallest counterexample `(m, n)`.
   - Also summarizes parity rules and prime-argument formulas ($f(p) = p, p-1, p+1, p^2+1, 1, 2, -1$).
2. **Dirichlet Convolution Explorer**
   - Choose functions $f$ and $g$ and upper bound `max_n` (`6`–`48`, default `24`).
   - Computes $(f * g)(n) = \sum_{d \mid n} f(d)\,g(n/d)$ and automatically checks for exact matches against all built-in functions.
   - Try: `totient * one` (`= id`), `mobius * one` (`= epsilon`), `one * one` (`= divisors`), `mobius * id` (`= totient`).
3. **Quadratic Residues & Modular Lab**
   - Enter an odd prime `p` (`3`–`2000`) and base integer `a` (`>= 2`).
   - Displays quadratic residues and non-residues mod `p`, the full Legendre symbol table $\left(\frac{a}{p}\right)$ via Euler's criterion, Wilson's theorem and Fermat's Little Theorem checks, and the smallest composite Fermat pseudoprime to base `a` below `10,000`.
4. **CRT Congruence Solver**
   - Enter one congruence per line and click **Solve System**.
   - Supported line formats:
     - `2 mod 3`
     - `x ≡ 2 (mod 3)`
     - `x = -1 mod 5`
     - `2, 3`
   - Supports **non-coprime moduli** — returns either the reduced solution `x ≡ r (mod lcm)` with step-by-step derivation, or a clear inconsistency error. (Maximum 50 lines per request.)

---

## 3. Command-Line Interface (CLI)

Run `python main.py --help` or `python main.py <command> --help` for full flags.

| Command | Description |
|---|---|
| `demo` | Run a showcase across core arithmetic functions, comparisons, Dirichlet convolution, and CRT. |
| `list` | List all 19 built-in number-theory functions and all domain filters. |
| `analyze <input>` | Discover conjectures on a built-in function or custom integer list. |
| `compare <a> <b>` | Discover affine relations, divisibility, and bounds between two built-ins. |
| `properties <name>` | Run multiplicativity, additivity, parity, and prime-law checks. |
| `convolve <f> <g>` | Compute Dirichlet convolution $f * g$ and match known functions. |
| `modular` | Quadratic residues, Legendre symbols, Wilson, Fermat, and pseudoprime search. |
| `crt <lines...>` | Solve a system of congruences via the Chinese Remainder Theorem. |

### Common CLI Examples

```bash
# Built-in demo and catalog
python main.py demo
python main.py list

# Analyze a built-in function (optional --domain, --length, --train-ratio, --all, --json)
python main.py analyze totient
python main.py analyze totient --length 40 --domain primes
python main.py analyze divisors --length 36 --all

# Analyze a custom sequence (starts at n=1 unless --start is given)
python main.py analyze "1, 2, 2, 3, 2, 4, 2, 4, 3, 4" --name d --start 1

# Compare two functions (automatically aligns overlapping index n)
python main.py compare carmichael totient --length 30
python main.py compare totient id --json

# Arithmetic properties scanner
python main.py properties mobius --max-n 40
python main.py properties omega --max-n 36

# Dirichlet convolution
python main.py convolve totient one --max-n 24
python main.py convolve mobius one --max-n 24

# Modular lab
python main.py modular --p 13 --a 2

# Chinese Remainder Theorem
python main.py crt "2 mod 3" "3 mod 5" "2 mod 7"
python main.py crt "x ≡ 2 (mod 6)" "x ≡ 5 (mod 9)"
```

---

## 4. Python API

```python
from conjecture_lab import (
    ConjectureEngine,
    analyze_modular_lab,
    analyze_multiplicativity,
    dirichlet_convolution,
    filter_sequence_by_domain,
    solve_crt,
)
from conjecture_lab.sequences import get_sequence

engine = ConjectureEngine(train_ratio=0.6)

# Single-function analysis with true domain indices
vals, start_idx = get_sequence("totient", 40)
p_vals, p_idxs = filter_sequence_by_domain(vals, start_idx, "primes")
report = engine.analyze(p_vals, name="phi[primes]", start_idx=p_idxs[0], indices=p_idxs)
print(report.to_text())

# Pairwise comparison (handles mismatched start indices)
lam, start_l = get_sequence("carmichael", 24)
phi, start_p = get_sequence("totient", 24)
print(engine.compare(lam, "carmichael", phi, "totient", start_idx=start_l, start_idx_b=start_p).to_text())

# Number-theory utilities
print(analyze_multiplicativity("divisors", max_n=36)["findings"])
print(dirichlet_convolution("totient", "one", max_n=20)["matches"])
print(analyze_modular_lab(prime_p=11, base_a=2)["smallest_pseudoprime"])
print(solve_crt([(2, 3), (3, 5), (2, 7)])["formatted"])
```

---

## 5. Built-In Number-Theory Functions

| Name | Start $n$ | Definition |
|---|---|---|
| `primes` | 1 | $n$-th prime number $p_n$ |
| `prime_pi` | 1 | Prime-counting function $\pi(n)$ |
| `prime_gaps` | 1 | Prime gap $p_{n+1} - p_n$ |
| `divisors` | 1 | Number of positive divisors $d(n)$ |
| `sigma` | 1 | Sum of positive divisors $\sigma(n)$ |
| `sigma2` | 1 | Sum of squares of divisors $\sigma_2(n)$ |
| `totient` | 1 | Euler's totient $\varphi(n)$ |
| `mobius` | 1 | Möbius function $\mu(n)$ |
| `liouville` | 1 | Liouville function $\lambda(n)$ |
| `omega` | 1 | Distinct prime factor count $\omega(n)$ |
| `big_omega` | 1 | Prime factor count with multiplicity $\Omega(n)$ |
| `carmichael` | 1 | Carmichael function $\lambda(n)$ |
| `spf` | 1 | Smallest prime factor of $n$ (with $\text{spf}(1)=1$) |
| `lpf` | 1 | Largest prime factor of $n$ (with $\text{lpf}(1)=1$) |
| `fermat` | 0 | Fermat numbers $2^{2^n} + 1$ (capped at $n=7$) |
| `id` | 1 | Identity arithmetic function $\mathrm{id}(n) = n$ |
| `one` | 1 | Constant arithmetic function $1(n) = 1$ |
| `epsilon` | 1 | Dirichlet unit $\varepsilon(n) = [n = 1]$ |
| `collatz` | 1 | Collatz stopping time to reach $1$ |

---

## 6. HTTP API Endpoints

When `python server.py` is running, the following JSON endpoints are available:

- `GET /api/sequences` — Lists built-in functions and domain filters.
- `POST /api/analyze` — `{input, name?, start_index?, domain?, length?, train_ratio?, include_refuted?}`
- `POST /api/compare` — `{seq_a, seq_b, length?, train_ratio?, include_refuted?}`
- `POST /api/number-theory/properties` — `{name, max_n?}` (`10..80`)
- `POST /api/number-theory/convolution` — `{f, g, max_n?}` (`6..48`)
- `POST /api/number-theory/modular` — `{p, a}` (`p` odd prime in `3..2000`)
- `POST /api/number-theory/crt` — `{congruences}` (newline-separated, max 50 lines)

Request bodies are capped at 1 MB.

---

## 7. Troubleshooting & Tips

- **"Domain left only X term(s)"**: Sparse filters like `primes` or `squares` discard most terms. Raise **Terms** (e.g., to `40`–`60`) so at least 4 terms remain.
- **No conjectures found**: Try increasing terms (multiplicativity/additivity needs enough factor pairs $(m, n, mn)$ in the training window) or applying a domain filter (`primes`, `squarefree`, `odd`).
- **Large integers in `fermat`**: Integers outside JavaScript's safe range ($|v| > 2^{53} - 1$) are serialized as **exact decimal strings** and handled with `BigInt` in the browser so previews, tooltips, counterexamples, and JSON exports never lose digits (e.g., $F_6 = 18446744073709551617$).
- **Score capped at `45.0`**: Happens when there are `0` holdout terms. Provide more terms so patterns can be checked out-of-sample.
- **Confirming ≠ proving**: Always check whether a discovered pattern holds beyond the tested range before relying on it in a proof.
