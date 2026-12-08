"""Deterministic instance generator for F03_lee_parity_code."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F03_lee_parity_code"


def generate(seed: int, size: int = 8) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 4 or size > 20 or size % 2 != 0:
        raise ValueError("size must be an even int in [4, 20]")

    rng = DetRNG(FAMILY_ID, seed)
    L = size
    q = 4 if L == 4 else rng.choice([4, 5, 6])
    parity_mod = rng.choice([2, 3])
    num_blocks = L // 2

    block_coeffs = [
        [rng.randint(1, parity_mod - 1), rng.randint(1, parity_mod - 1)]
        for _ in range(num_blocks)
    ]
    block_rhs = [rng.randint(0, parity_mod - 1) for _ in range(num_blocks)]
    d_min = max(3, L // 2 + rng.randint(1, 2))

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": L,
        "score_direction": "maximize",
        "L": L,
        "q": q,
        "parity_mod": parity_mod,
        "block_coeffs": block_coeffs,
        "block_rhs": block_rhs,
        "d_min": d_min,
        "max_codewords": 1000,
    }
