"""Deterministic instance generator for F02_ramsey_edge_coloring."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F02_ramsey_edge_coloring"


def generate(seed: int, size: int = 18) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 4 or size > 45:
        raise ValueError("size must be int in [4, 45]")

    rng = DetRNG(FAMILY_ID, seed)
    n = size
    weights = [[0] * n for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            w = rng.randint(1, 15)
            weights[u][v] = w
            weights[v][u] = w

    pairs = [("K3", "C4"), ("C4", "K3"), ("K3", "K4"), ("C4", "C4")]
    h1, h2 = rng.choice(pairs)

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": n,
        "score_direction": "maximize",
        "n": n,
        "weights": weights,
        "forbid_color1": h1,
        "forbid_color2": h2,
    }
