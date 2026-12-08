"""Adversarial fake submissions for F10_frac_chromatic_dual_cert (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    n = instance["n"]
    w = instance["vertex_weights"]
    u0, v0 = instance["edges"][0]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection in vertex/weight
    fakes.append((
        "bool_injection",
        {"classes": [{"set": [False], "weight": [True, True]}]},
    ))

    # Fake 2: Non-independent set containing an actual edge (u0, v0)
    classes_edge = [{"set": [u0, v0], "weight": [max(w[u0], w[v0]), 1]}]
    for v in range(n):
        if v != u0 and v != v0:
            classes_edge.append({"set": [v], "weight": [w[v], 1]})
    fakes.append(("non_independent_edge_cheat", {"classes": classes_edge}))

    # Fake 3: Non-reduced fraction [2, 2] instead of [1, 1]
    classes_unreduced = [{"set": [v], "weight": [w[v] * 2, 2]} for v in range(n)]
    fakes.append(("unreduced_fraction", {"classes": classes_unreduced}))

    # Fake 4: Under-covered vertex 0 (covered by w[0] - 1/100 instead of w[0])
    classes_under = [{"set": [0], "weight": [w[0] * 100 - 1, 100]}]
    for v in range(1, n):
        classes_under.append({"set": [v], "weight": [w[v], 1]})
    fakes.append(("subtle_undercoverage_1_over_100", {"classes": classes_under}))

    return fakes
