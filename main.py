"""CLI entry point for ConjectureLab (Number Theory Discovery & Modular Lab)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Tuple

from conjecture_lab.engine import ConjectureEngine
from conjecture_lab.number_theory import (
    DOMAIN_FILTERS,
    analyze_modular_lab,
    analyze_multiplicativity,
    dirichlet_convolution,
    filter_sequence_by_domain,
    solve_crt,
)
from conjecture_lab.sequences import BUILTIN_SEQUENCES, get_sequence, parse_sequence
from server import _parse_crt_lines


def _print_json_or_text(data: dict, text: str, as_json: bool) -> None:
    print(json.dumps(data, indent=2) if as_json else text)


def cmd_demo(args: argparse.Namespace) -> int:
    engine = ConjectureEngine()
    targets: List[Tuple[str, int, str]] = [
        ("totient", 30, "all"),
        ("totient", 40, "primes"),
        ("sigma", 30, "all"),
        ("divisors", 36, "all"),
        ("mobius", 30, "all"),
        ("carmichael", 30, "all"),
        ("omega", 30, "all"),
        ("primes", 25, "all"),
    ]
    for name, length, domain in targets:
        seq, start_idx = get_sequence(name, length)
        if domain != "all":
            seq, indices = filter_sequence_by_domain(seq, start_idx, domain)
            report = engine.analyze(
                seq,
                name=f"{name} [{domain}]",
                start_idx=indices[0],
                include_refuted=args.all,
                indices=indices,
            )
        else:
            report = engine.analyze(seq, name=name, start_idx=start_idx, include_refuted=args.all)
        print(report.to_text())
        print()

    for name_a, name_b in [("carmichael", "totient"), ("totient", "id"), ("id", "sigma")]:
        seq_a, start_a = get_sequence(name_a, 24)
        seq_b, start_b = get_sequence(name_b, 24)
        print(
            engine.compare(
                seq_a,
                name_a,
                seq_b,
                name_b,
                start_idx=start_a,
                start_idx_b=start_b,
                include_refuted=args.all,
            ).to_text()
        )
        print()

    conv = dirichlet_convolution("totient", "one", max_n=20)
    print("=== Dirichlet Convolution: totient * one ===")
    print(f"Matches: {', '.join(conv['matches']) or 'none'}")
    print()

    crt = solve_crt([(2, 3), (3, 5), (2, 7)])
    print("=== CRT Example ===")
    print(crt["formatted"])
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    engine = ConjectureEngine(train_ratio=args.train_ratio)
    if args.input in BUILTIN_SEQUENCES:
        seq, default_start = get_sequence(args.input, args.length)
        start_idx = default_start if args.start is None else args.start
        name = args.name or args.input
    else:
        seq = parse_sequence(args.input)
        start_idx = 1 if args.start is None else args.start
        name = args.name or "f"

    if args.domain != "all":
        seq, indices = filter_sequence_by_domain(seq, start_idx, args.domain)
        if len(seq) < 4:
            raise ValueError(f"Domain '{args.domain}' left only {len(seq)} term(s). Increase --length.")
        report_name = f"{name} [{args.domain}]"
        report_start = indices[0]
    else:
        indices = [start_idx + i for i in range(len(seq))]
        report_name = name
        report_start = start_idx

    report = engine.analyze(
        seq,
        name=report_name,
        start_idx=report_start,
        include_refuted=args.all,
        indices=indices,
    )
    print(report.to_json() if args.json else report.to_text())
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    engine = ConjectureEngine(train_ratio=args.train_ratio)
    seq_a, start_a = get_sequence(args.seq_a, args.length)
    seq_b, start_b = get_sequence(args.seq_b, args.length)
    common_start = max(start_a, start_b)
    if start_a < common_start:
        seq_a, _ = get_sequence(args.seq_a, args.length + (common_start - start_a))
    if start_b < common_start:
        seq_b, _ = get_sequence(args.seq_b, args.length + (common_start - start_b))
    report = engine.compare(
        seq_a,
        args.seq_a,
        seq_b,
        args.seq_b,
        start_idx=start_a,
        start_idx_b=start_b,
        include_refuted=args.all,
    )
    print(report.to_json() if args.json else report.to_text())
    return 0


def cmd_properties(args: argparse.Namespace) -> int:
    data = analyze_multiplicativity(args.name, max_n=args.max_n)
    lines = [f"=== Arithmetic Properties: {data['name']} (1..{data['max_n']}) ==="]
    for p in data["properties"]:
        status = "YES" if p["holds"] else "NO "
        if p["counterexample"]:
            ce = p["counterexample"]
            extra = f"fails at (m={ce['m']}, n={ce['n']}): f(mn)={ce['f_mn']} != {ce['expected']}"
        else:
            extra = f"{p['tested_pairs']} pairs tested"
        lines.append(f"  [{status}] {p['label']:<26} {extra}")
    for f in data["findings"]:
        lines.append(f"  * {f}")
    _print_json_or_text(data, "\n".join(lines), args.json)
    return 0


def cmd_convolve(args: argparse.Namespace) -> int:
    data = dirichlet_convolution(args.f, args.g, max_n=args.max_n)
    lines = [
        f"=== Dirichlet Convolution: {data['f']} * {data['g']} (1..{data['max_n']}) ===",
        f"  {data['formula']}",
        f"  Values: {data['values']}",
        f"  Matches: {', '.join(data['matches']) if data['matches'] else 'none'}",
    ]
    _print_json_or_text(data, "\n".join(lines), args.json)
    return 0


def cmd_modular(args: argparse.Namespace) -> int:
    data = analyze_modular_lab(prime_p=args.p, base_a=args.a)
    lines = [
        f"=== Modular Lab (p={data['p']}, a={data['a']}) ===",
        f"  Quadratic residues: {data['quadratic_residues']}",
        f"  Non-residues:       {data['non_residues']}",
    ]
    for t in data["theorems"]:
        badge = "OK  " if t["holds"] else "FAIL"
        lines.append(f"  [{badge}] {t['name']}: {t['statement']} ({t['detail']})")
    if data["smallest_pseudoprime"]:
        lines.append(f"  Smallest Fermat pseudoprime to base {data['a']}: {data['smallest_pseudoprime']}")
    _print_json_or_text(data, "\n".join(lines), args.json)
    return 0


def cmd_crt(args: argparse.Namespace) -> int:
    pairs = _parse_crt_lines("\n".join(args.congruences))
    data = solve_crt(pairs)
    if not data["solvable"]:
        lines = [f"Unsolvable: {data['error']}"]
    else:
        lines = [f"=== CRT Solution ===", f"  {data['formatted']}"]
        lines.extend(f"  - {step}" for step in data["steps"])
    _print_json_or_text(data, "\n".join(lines), args.json)
    return 0


def cmd_list(_: argparse.Namespace) -> int:
    print("Available built-in number-theory functions:")
    for name in sorted(BUILTIN_SEQUENCES):
        _, start_idx, desc = BUILTIN_SEQUENCES[name]
        print(f"  {name:<12} (start n={start_idx})  {desc}")
    print("\nAvailable domain filters:")
    for key, (label, _) in DOMAIN_FILTERS.items():
        print(f"  {key:<12} {label}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="conjecture-lab",
        description="Automated Number Theory Conjecture Discovery & Modular Lab.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Run number-theory discovery across built-in arithmetic functions.")
    p_demo.add_argument("--all", action="store_true", help="Include refuted candidates.")
    p_demo.set_defaults(func=cmd_demo)

    p_analyze = sub.add_parser("analyze", help="Analyze a built-in arithmetic function or custom integer sequence.")
    p_analyze.add_argument("input", help="Built-in name or comma-separated integers.")
    p_analyze.add_argument("--name", help="Symbol name for the function.")
    p_analyze.add_argument("--start", type=int, default=None, help="Starting index n.")
    p_analyze.add_argument("--length", type=int, default=30, help="Terms to generate for built-ins.")
    p_analyze.add_argument(
        "--domain",
        default="all",
        choices=sorted(DOMAIN_FILTERS),
        help="Restrict evaluation to a number-theory domain (e.g., primes, squarefree).",
    )
    p_analyze.add_argument("--train-ratio", type=float, default=0.6, help="Fraction of terms used for discovery.")
    p_analyze.add_argument("--all", action="store_true", help="Include refuted candidates.")
    p_analyze.add_argument("--json", action="store_true", help="Output JSON.")
    p_analyze.set_defaults(func=cmd_analyze)

    p_compare = sub.add_parser("compare", help="Discover identities, divisibility, and bounds between two functions.")
    p_compare.add_argument("seq_a", help="First built-in function name.")
    p_compare.add_argument("seq_b", help="Second built-in function name.")
    p_compare.add_argument("--length", type=int, default=24, help="Terms to compare.")
    p_compare.add_argument("--train-ratio", type=float, default=0.6, help="Fraction of terms used for discovery.")
    p_compare.add_argument("--all", action="store_true", help="Include refuted candidates.")
    p_compare.add_argument("--json", action="store_true", help="Output JSON.")
    p_compare.set_defaults(func=cmd_compare)

    p_props = sub.add_parser("properties", help="Test multiplicativity, additivity, parity, and prime laws.")
    p_props.add_argument("name", help="Built-in function name.")
    p_props.add_argument("--max-n", type=int, default=36, help="Upper bound n to test (default: 36).")
    p_props.add_argument("--json", action="store_true", help="Output JSON.")
    p_props.set_defaults(func=cmd_properties)

    p_conv = sub.add_parser("convolve", help="Compute Dirichlet convolution (f * g)(n) and match known functions.")
    p_conv.add_argument("f", help="First built-in function name.")
    p_conv.add_argument("g", help="Second built-in function name.")
    p_conv.add_argument("--max-n", type=int, default=24, help="Upper bound n to compute (default: 24).")
    p_conv.add_argument("--json", action="store_true", help="Output JSON.")
    p_conv.set_defaults(func=cmd_convolve)

    p_mod = sub.add_parser("modular", help="Analyze quadratic residues, Legendre symbols, Wilson, and Fermat.")
    p_mod.add_argument("--p", type=int, default=11, help="Odd prime modulus p (3..2000).")
    p_mod.add_argument("--a", type=int, default=2, help="Base integer a for Fermat & pseudoprime search.")
    p_mod.add_argument("--json", action="store_true", help="Output JSON.")
    p_mod.set_defaults(func=cmd_modular)

    p_crt = sub.add_parser("crt", help="Solve a system of congruences via the Chinese Remainder Theorem.")
    p_crt.add_argument("congruences", nargs="+", help="Congruences such as '2 mod 3' or 'x ≡ 3 (mod 5)'.")
    p_crt.add_argument("--json", action="store_true", help="Output JSON.")
    p_crt.set_defaults(func=cmd_crt)

    p_list = sub.add_parser("list", help="List built-in number-theory functions and domain filters.")
    p_list.set_defaults(func=cmd_list)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
