"""ConjectureLab: Automated Number Theory Discovery & Modular Lab."""

from .engine import ConjectureEngine, Conjecture, DiscoveryReport
from .number_theory import (
    DOMAIN_FILTERS,
    analyze_modular_lab,
    analyze_multiplicativity,
    dirichlet_convolution,
    filter_sequence_by_domain,
    legendre_symbol,
    solve_crt,
)
from .sequences import BUILTIN_SEQUENCES, is_prime, parse_sequence

__all__ = [
    "ConjectureEngine",
    "Conjecture",
    "DiscoveryReport",
    "BUILTIN_SEQUENCES",
    "DOMAIN_FILTERS",
    "analyze_modular_lab",
    "analyze_multiplicativity",
    "dirichlet_convolution",
    "filter_sequence_by_domain",
    "is_prime",
    "legendre_symbol",
    "parse_sequence",
    "solve_crt",
]
