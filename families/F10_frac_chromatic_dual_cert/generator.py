"""Deterministic instance generator for F10_frac_chromatic_dual_cert."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG

FAMILY_ID = "F10_frac_chromatic_dual_cert"


def generate(seed: int, size: int = 20) -> dict[str, Any]:
    if type(seed) is not int:
        raise TypeError("seed must be strict int")
    if type(size) is not int or size < 5 or size > 45:
        raise ValueError("size must be int in [5, 45]")

    rng = DetRNG(FAMILY_ID, seed)
    n = size
    edge_set: set[tuple[int, int]] = set()

    # Plant a 5-cycle on vertices 0..4 so fractionality is structurally present
    for i in range(5):
        u, v = i, (i + 1) % 5
        edge_set.add((min(u, v), max(u, v)))

    # Add random edges with ~40% density
    for u in range(n):
        for v in range(u + 1, n):
            if rng.randrange(100) < 40:
                edge_set.add((u, v))

    edges = [[u, v] for u, v in sorted(edge_set)]
    vertex_weights = [rng.randint(1, 5) for _ in range(n)]

    return {
        "family": FAMILY_ID,
        "seed": seed,
        "size": n,
        "score_direction": "minimize",
        "n": n,
        "edges": edges,
        "vertex_weights": vertex_weights,
        "max_sets": 200,
        "max_den": 1_000_000,
        "max_num": 1_000_000_000,
    }
