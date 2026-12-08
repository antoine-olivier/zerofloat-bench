"""Deterministic instance generator for F07_pattern_avoid_perm_stat."""

from __future__ import annotations

import itertools
from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F07_pattern_avoid_perm_stat"


def generate(seed: int, size: int = 14) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 5 or size > 24:
        raise ValueError("size must be int in [5, 24]")

    rng = DetRNG(FAMILY_ID, seed)
    n = size
    # All non-monotone length-4 patterns
    all_pats = [
        list(p)
        for p in itertools.permutations(range(4))
        if p != (0, 1, 2, 3) and p != (3, 2, 1, 0)
    ]
    forbidden_patterns = rng.sample(all_pats, 2)
    reward_matrix = [[rng.randint(1, 20) for _ in range(n)] for _ in range(n)]
    peak_bonus = rng.randint(3, 12)

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": n,
        "score_direction": "maximize",
        "n": n,
        "forbidden_patterns": forbidden_patterns,
        "reward_matrix": reward_matrix,
        "peak_bonus": peak_bonus,
    }
