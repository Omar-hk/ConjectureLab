# ConjectureLab

An automated **number-theory conjecture discovery engine and modular arithmetic lab** written in pure Python (zero external dependencies) using exact rational arithmetic (`fractions.Fraction`).

## Documentation

- **[OVERVIEW.md](OVERVIEW.md)** — What ConjectureLab is, why to use it, and its scope/limitations.
- **[MANUAL.md](MANUAL.md)** — Complete user manual for the Web UI, CLI, HTTP API, Python API, built-in functions, and troubleshooting.

## Quickstart

### Web UI

```bash
python server.py
```

Opens ConjectureLab on `http://127.0.0.1:8000` with three workspaces: **Analyze Function**, **Compare Pair**, and **Number Theory Lab**.

### Command Line

```bash
python main.py demo
python main.py list
python main.py analyze totient
python main.py analyze totient --length 40 --domain primes
python main.py compare carmichael totient
python main.py properties divisors --max-n 36
python main.py convolve totient one --max-n 24
python main.py modular --p 11 --a 2
python main.py crt "2 mod 3" "3 mod 5" "2 mod 7"
```

### Tests

```bash
python -m unittest discover -s tests -v
```

## Architecture

- `conjecture_lab/expr.py` — Exact rational formatting, polynomial evaluation, and complexity scoring.
- `conjecture_lab/sequences.py` — 19 built-in number-theory functions, primality helper (`is_prime`), and custom integer parser.
- `conjecture_lab/discoverers.py` — Number-theory discoverers: exact domain-indexed polynomials, multiplicativity/additivity/prime-value/parity laws, exact & eventual modular congruences and residue periods, and pairwise affine/divisibility/order relations.
- `conjecture_lab/number_theory.py` — Domain filters, multiplicativity & parity scanner, Dirichlet convolution with identity matching, quadratic residues / Legendre / Wilson / Fermat / pseudoprime lab, and generalized CRT solver.
- `conjecture_lab/verifier.py` — Holdout extrapolation verifier, counterexample finder, and Occam's-razor interestingness scorer.
- `conjecture_lab/engine.py` — `ConjectureEngine` orchestrator (with index-aligned `compare`) and structured text/JSON `DiscoveryReport`.
- `server.py` — Zero-dependency HTTP server powering the Web UI and JSON API.
- `main.py` — Command-line interface with full feature parity.
- `web/` — Dark-mode HTML/CSS/JS frontend with SVG plotting and interactive Number Theory Lab.
