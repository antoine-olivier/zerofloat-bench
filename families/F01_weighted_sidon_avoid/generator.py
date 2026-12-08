"""Deterministic instance generator for F01_weighted_sidon_avoid."""

from __future__ import annotations

import math
from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F01_weighted_sidon_avoid"


def generate(seed: int, size: int = 60) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 4 or size > 2000:
        raise ValueError("size must be int in [4, 2000]")

    rng = DetRNG(FAMILY_ID, seed)
    weights = [rng.randint(1, 10) for _ in range(size)]

    # Candidate coprime 3-term pairs (a, b) with 1 <= a <= b <= 4
    cand_3 = [(a, b) for a in range(1, 5) for b in range(a, 5) if math.gcd(a, b) == 1]
    n_3 = 1 if size < 15 else 2
    forbidden_3term = [list(p) for p in rng.sample(cand_3, n_3)]

    # Candidate coprime 4-term Sidon pairs (p, q) with 1 <= p <= q <= 3
    cand_4 = [(p, q) for p in range(1, 4) for q in range(p, 4) if math.gcd(p, q) == 1]
    forbidden_sidon = [list(rng.choice(cand_4))]

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": size,
        "score_direction": "maximize",
        "N": size,
        "weights": weights,
        "forbidden_3term": forbidden_3term,
        "forbidden_sidon": forbidden_sidon,
    }
