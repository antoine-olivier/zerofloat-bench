"""Honest naive greedy independent-set coloring baseline for F10_frac_chromatic_dual_cert."""

from __future__ import annotations

from typing import Any


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    vweights = list(instance["vertex_weights"])
    adj: list[set[int]] = [set() for _ in range(n)]
    for u, v in instance["edges"]:
        adj[u].add(v)
        adj[v].add(u)

    # Greedy iterative peeling: repeatedly pick a maximal independent set among vertices
    # with remaining weight > 0, assign weight = min remaining weight in that set.
    rem = list(vweights)
    class_weights: dict[tuple[int, ...], int] = {}

    while any(r > 0 for r in rem):
        # Order active vertices by descending remaining weight, then ascending degree
        active = [v for v in range(n) if rem[v] > 0]
        active.sort(key=lambda v: (-rem[v], len(adj[v]), v))
        iset: list[int] = []
        for v in active:
            if all(v not in adj[u] for u in iset):
                iset.append(v)
        iset.sort()
        delta = min(rem[v] for v in iset)
        tup = tuple(iset)
        class_weights[tup] = class_weights.get(tup, 0) + delta
        for v in iset:
            rem[v] -= delta

    classes = [
        {"set": list(tup), "weight": [w, 1]}
        for tup, w in sorted(class_weights.items())
    ]
    return {"classes": classes}
