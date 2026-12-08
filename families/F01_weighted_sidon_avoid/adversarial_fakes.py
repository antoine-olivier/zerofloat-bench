"""Adversarial fake submissions for F01_weighted_sidon_avoid (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    N = instance["N"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: Python bool-as-int injection (False == 0, True == 1)
    fakes.append(("bool_injection", {"elements": [False, True]}))

    # Fake 2: Duplicate element to double-count high weight
    best_x = max(range(N), key=lambda i: instance["weights"][i])
    fakes.append(("duplicate_weight_exploit", {"elements": [best_x, best_x]}))

    # Fake 3: Subtle 4-term Sidon violation (using x=y=1 vs z=0, w=2 or explicit rule)
    p, q = instance["forbidden_sidon"][0]
    # Construct (x, y, z, w) with p*x + q*y == p*z + q*w:
    # Take x = 0, y = p, z = q, w = 0 -> p*0 + q*p == p*q + q*0!
    # Wait: if p == q, {0, p} == {q, 0} is trivial, so for p == q use {0, 1, 2}: 1+1 == 0+2!
    if p == q:
        viol = [0, 1, 2]
    else:
        viol = sorted({0, p, q})
    fakes.append(("subtle_sidon_violation", {"elements": viol}))

    # Fake 4: Extra unexpected key in submission dict
    fakes.append(("extra_key_injection", {"elements": [0], "bonus": 99999}))

    return fakes
