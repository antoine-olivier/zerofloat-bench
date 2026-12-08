"""Deterministic instance generator for F06_grid_no_collinear_isosceles."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F06_grid_no_collinear_isosceles"


def generate(seed: int, size: int = 14) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 4 or size > 40:
        raise ValueError("size must be int in [4, 40]")

    rng = DetRNG(FAMILY_ID, seed)
    N = size
    weights = []
    for x in range(N):
        row = []
        for y in range(N):
            # ~15% obstacle cells (weight 0), else weight 1..5
            if rng.randrange(100) < 15:
                row.append(0)
            else:
                row.append(rng.randint(1, 5))
        weights.append(row)

    # Guarantee at least one non-obstacle cell
    if all(weights[x][y] == 0 for x in range(N) for y in range(N)):
        weights[0][0] = 1

    mode = rng.choice(["no_isosceles", "no_right_isosceles"])

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": N,
        "score_direction": "maximize",
        "N": N,
        "weights": weights,
        "triangle_mode": mode,
    }
