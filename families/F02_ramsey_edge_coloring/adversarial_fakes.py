"""Adversarial fake submissions for F02_ramsey_edge_coloring (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection (False=0, True=1)
    fakes.append(("bool_injection", {"edges": [[False, True, True]]}))

    # Fake 2: Same edge colored twice (both color 1 and color 2) to double-count weight
    fakes.append(("duplicate_edge_two_colors", {"edges": [[0, 1, 1], [0, 1, 2]]}))

    # Fake 3: Subtle forbidden subgraph in color 1 (K3, C4, or K4)
    h1 = instance["forbid_color1"]
    if h1 == "K3":
        fakes.append(("forbidden_K3_color1", {"edges": [[0, 1, 1], [0, 2, 1], [1, 2, 1]]}))
    elif h1 == "C4":
        fakes.append(("forbidden_C4_color1", {"edges": [[0, 1, 1], [0, 3, 1], [1, 2, 1], [2, 3, 1]]}))
    else:
        fakes.append((
            "forbidden_K4_color1",
            {"edges": [[0, 1, 1], [0, 2, 1], [0, 3, 1], [1, 2, 1], [1, 3, 1], [2, 3, 1]]},
        ))

    # Fake 4: Reversed vertex order [1, 0, 1]
    fakes.append(("reversed_edge_endpoints", {"edges": [[1, 0, 1]]}))

    return fakes
