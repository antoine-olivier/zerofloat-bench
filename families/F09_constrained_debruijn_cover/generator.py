"""Deterministic instance generator for F09_constrained_debruijn_cover."""

from __future__ import annotations

import itertools
from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F09_constrained_debruijn_cover"


def generate(seed: int, size: int = 48) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 6 or size > 300:
        raise ValueError("size must be int in [6, 300]")

    rng = DetRNG(FAMILY_ID, seed)
    L = size
    sigma = 2 if L <= 12 else rng.choice([2, 3])
    k = 3 if L <= 12 else 4

    all_3 = [list(t) for t in itertools.product(range(sigma), repeat=3) if t != (0, 0, 0)]
    n_forb = 2 if sigma == 2 else 5
    forbidden_factors = sorted(rng.sample(all_3, n_forb))

    kmer_weights = [rng.randint(1, 15) for _ in range(sigma ** k)]

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": L,
        "score_direction": "maximize",
        "L": L,
        "sigma": sigma,
        "k": k,
        "forbidden_factors": forbidden_factors,
        "kmer_weights": kmer_weights,
    }
