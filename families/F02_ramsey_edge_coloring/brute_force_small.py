"""Exact exhaustive brute-force solver on small sizes (n <= 5) for F02_ramsey_edge_coloring."""

from __future__ import annotations

import itertools
from typing import Any

from families.F02_ramsey_edge_coloring.generator import generate
from families.F02_ramsey_edge_coloring.verifier_a import verify as verify_a
from families.F02_ramsey_edge_coloring.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    if n > 5:
        raise ValueError("brute_force is intended for n <= 5 (3^10 = 59049 states)")

    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    best_score = -1
    best_edges: list[list[int]] = []
    checked = 0
    valid_count = 0

    for colors in itertools.product((0, 1, 2), repeat=len(pairs)):
        edges = [[u, v, c] for (u, v), c in zip(pairs, colors) if c != 0]
        sub = {"edges": edges}
        ra = verify_a(instance, sub)
        rb = verify_b(instance, sub)
        assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
            f"Divergence on {edges}: A={ra} B={rb}"
        )
        checked += 1
        if ra["valid"]:
            valid_count += 1
            sc = ra["score"]["num"]
            if sc > best_score:
                best_score = sc
                best_edges = edges

    return {
        "n": n,
        "checked": checked,
        "valid_count": valid_count,
        "best_score": {"num": best_score, "den": 1},
        "best_submission": {"edges": best_edges},
    }


if __name__ == "__main__":
    inst = generate(seed=202, size=4)
    print(brute_force(inst))
