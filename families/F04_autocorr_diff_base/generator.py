"""Deterministic instance generator for F04_autocorr_diff_base."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F04_autocorr_diff_base"


def generate(seed: int, size: int = 24) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 4 or size > 250:
        raise ValueError("size must be int in [4, 250]")

    rng = DetRNG(FAMILY_ID, seed)
    weights = [rng.randint(1, 6) for _ in range(2 * size - 1)]

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": size,
        "score_direction": "minimize",
        "n": size,
        "weights": weights,
        "max_entry": 1_000_000,
    }
