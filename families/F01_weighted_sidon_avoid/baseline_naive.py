"""Honest naive greedy baseline for F01_weighted_sidon_avoid."""

from __future__ import annotations

from typing import Any

from families.F01_weighted_sidon_avoid.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    N = instance["N"]
    weights = instance["weights"]
    # Greedy by descending weight, tie-break by index
    order = sorted(range(N), key=lambda x: (-weights[x], x))
    chosen: list[int] = []
    for cand in order:
        trial = sorted(chosen + [cand])
        if verify(instance, {"elements": trial})["valid"]:
            chosen = trial
    return {"elements": chosen}
