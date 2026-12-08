"""Adversarial fake submissions for F08_littlewood_l4_merit (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    n = instance["n"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection
    fakes.append(("bool_injection", {"coeffs": [True] * n}))

    # Fake 2: Single spike [1, 0, ..., 0] achieving 0 sidelobe energy but violating min_nnz
    fakes.append(("sparse_spike_below_min_nnz", {"coeffs": [1] + [0] * (n - 1)}))

    # Fake 3: Out-of-alphabet coefficient (2) to inflate denominator E^2
    fakes.append(("coeff_out_of_ternary_set", {"coeffs": [2] + [1] * (n - 1)}))

    # Fake 4: Float 1.0 instead of int 1
    fakes.append(("float_injection", {"coeffs": [1.0] + [1] * (n - 1)}))

    return fakes
