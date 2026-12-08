"""Deterministic instance generator for F05_sparse_ternary_det."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F05_sparse_ternary_det"


def generate(seed: int, size: int = 10) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 3 or size > 30:
        raise ValueError("size must be int in [3, 30]")

    rng = DetRNG(FAMILY_ID, seed)
    n = size
    off_diag = [(i, j) for i in range(n) for j in range(n) if i != j]
    n_forb = max(1, (20 * len(off_diag)) // 100)
    forbidden = sorted(rng.sample(off_diag, n_forb))

    avail = n * n - len(forbidden)
    max_nnz = max(n, min(avail, (65 * n * n) // 100))

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": n,
        "score_direction": "maximize",
        "n": n,
        "forbidden_zeros": [[i, j] for i, j in forbidden],
        "max_nnz": max_nnz,
    }
