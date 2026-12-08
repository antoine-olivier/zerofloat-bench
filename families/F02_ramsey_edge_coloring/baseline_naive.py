"""Honest naive greedy baseline for F02_ramsey_edge_coloring."""

from __future__ import annotations

from typing import Any

from families.F02_ramsey_edge_coloring.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    weights = instance["weights"]
    # Sort all edges by descending weight
    all_edges = [(weights[u][v], u, v) for u in range(n) for v in range(u + 1, n)]
    all_edges.sort(key=lambda t: (-t[0], t[1], t[2]))

    chosen: list[list[int]] = []
    for _, u, v in all_edges:
        for c in (1, 2):
            trial = sorted(chosen + [[u, v, c]], key=lambda e: (e[0], e[1]))
            if verify(instance, {"edges": trial})["valid"]:
                chosen = trial
                break
    return {"edges": chosen}
