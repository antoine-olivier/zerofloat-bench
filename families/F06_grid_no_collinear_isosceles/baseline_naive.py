"""Honest naive greedy baseline for F06_grid_no_collinear_isosceles."""

from __future__ import annotations

from typing import Any

from families.F06_grid_no_collinear_isosceles.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    N = instance["N"]
    weights = instance["weights"]
    cells = [
        (weights[x][y], x, y)
        for x in range(N)
        for y in range(N)
        if weights[x][y] > 0
    ]
    cells.sort(key=lambda t: (-t[0], t[1], t[2]))

    chosen: list[list[int]] = []
    for _, x, y in cells:
        trial = sorted(chosen + [[x, y]])
        if verify(instance, {"points": trial})["valid"]:
            chosen = trial
    return {"points": chosen}
