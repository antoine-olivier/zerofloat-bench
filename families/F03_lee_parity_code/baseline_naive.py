"""Honest naive greedy baseline for F03_lee_parity_code."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG


def _lee_dist(u: list[int], v: list[int], q: int) -> int:
    return sum(min((a - b) % q, (b - a) % q) for a, b in zip(u, v))


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    L = instance["L"]
    q = instance["q"]
    m = instance["parity_mod"]
    coeffs = instance["block_coeffs"]
    rhs = instance["block_rhs"]
    d_min = instance["d_min"]

    # Valid 2-symbol pairs per block
    valid_blocks: list[list[tuple[int, int]]] = []
    for b in range(L // 2):
        a0, a1 = coeffs[b]
        rb = rhs[b]
        pairs = [(x, y) for x in range(q) for y in range(q) if (a0 * x + a1 * y) % m == rb]
        valid_blocks.append(pairs)

    rng = DetRNG("F03_baseline", instance["seed"] + 7)
    chosen: list[list[int]] = []
    # Sample random parity-valid words and greedily accept if Lee distance >= d_min
    for _ in range(1500):
        w: list[int] = []
        for b in range(L // 2):
            x, y = rng.choice(valid_blocks[b])
            w.append(x)
            w.append(y)
        if all(_lee_dist(w, c, q) >= d_min for c in chosen):
            chosen.append(w)

    chosen.sort()
    return {"codewords": chosen}
