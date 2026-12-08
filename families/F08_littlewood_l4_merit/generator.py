"""Deterministic instance generator for F08_littlewood_l4_merit."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F08_littlewood_l4_merit"


def generate(seed: int, size: int = 32) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 4 or size > 200:
        raise ValueError("size must be int in [4, 200]")

    rng = DetRNG(FAMILY_ID, seed)
    n = size
    # Either pure Littlewood (min_nnz == n) or dense ternary (ceil(0.8 * n))
    pure = rng.randrange(2) == 0
    min_nnz = n if pure else (4 * n + 4) // 5
    lag_weights = [rng.randint(1, 4) for _ in range(n - 1)]

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": n,
        "score_direction": "minimize",
        "n": n,
        "min_nnz": min_nnz,
        "lag_weights": lag_weights,
    }
