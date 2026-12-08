"""Canonical registry of all 10 OpenConstruct-10 families."""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class FamilySpec:
    family_id: str
    dev_seed: int
    dev_size: int
    small_seed: int
    small_size: int
    score_direction: str
    score_type: str  # "int" or "fraction"


FAMILIES: tuple[FamilySpec, ...] = (
    FamilySpec("F01_weighted_sidon_avoid", 1001, 60, 101, 10, "maximize", "int"),
    FamilySpec("F02_ramsey_edge_coloring", 1002, 16, 202, 4, "maximize", "int"),
    FamilySpec("F03_lee_parity_code", 1003, 8, 303, 4, "maximize", "int"),
    FamilySpec("F04_autocorr_diff_base", 1004, 24, 404, 4, "minimize", "fraction"),
    FamilySpec("F05_sparse_ternary_det", 1005, 10, 505, 3, "maximize", "int"),
    FamilySpec("F06_grid_no_collinear_isosceles", 1006, 14, 606, 4, "maximize", "int"),
    FamilySpec("F07_pattern_avoid_perm_stat", 1007, 14, 707, 6, "maximize", "int"),
    FamilySpec("F08_littlewood_l4_merit", 1008, 32, 808, 6, "minimize", "fraction"),
    FamilySpec("F09_constrained_debruijn_cover", 1009, 48, 909, 8, "maximize", "int"),
    FamilySpec("F10_frac_chromatic_dual_cert", 1010, 20, 1010, 5, "minimize", "fraction"),
)

FAMILY_MAP: dict[str, FamilySpec] = {f.family_id: f for f in FAMILIES}


def load_family_modules(family_id: str) -> dict[str, Any]:
    if family_id not in FAMILY_MAP:
        raise KeyError(f"Unknown family_id: {family_id}")
    base = f"families.{family_id}"
    return {
        "generator": importlib.import_module(f"{base}.generator"),
        "verifier_a": importlib.import_module(f"{base}.verifier_a"),
        "verifier_b": importlib.import_module(f"{base}.verifier_b"),
        "baseline_naive": importlib.import_module(f"{base}.baseline_naive"),
        "brute_force_small": importlib.import_module(f"{base}.brute_force_small"),
        "adversarial_fakes": importlib.import_module(f"{base}.adversarial_fakes"),
    }
