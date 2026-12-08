"""Adversarial fake submissions for F06_grid_no_collinear_isosceles (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    N = instance["N"]
    weights = instance["weights"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection
    fakes.append(("bool_injection", {"points": [[False, True]]}))

    # Fake 2: Subtle diagonal collinear triple (0,0), (1,1), (2,2) or any 3 collinear non-obstacle points
    col_pts = None
    for x in range(N):
        row_ok = [[x, y] for y in range(N) if weights[x][y] > 0]
        if len(row_ok) >= 3:
            col_pts = row_ok[:3]
            break
    if col_pts is None:
        col_pts = [[0, 0], [0, 1], [0, 2]]
    fakes.append(("collinear_triple", {"points": col_pts}))

    # Fake 3: Right isosceles triangle (violates BOTH no_isosceles and no_right_isosceles)
    tri_pts = None
    for x in range(N - 1):
        for y in range(N - 1):
            if weights[x][y] > 0 and weights[x + 1][y] > 0 and weights[x][y + 1] > 0:
                tri_pts = sorted([[x, y], [x + 1, y], [x, y + 1]])
                break
        if tri_pts is not None:
            break
    if tri_pts is None:
        tri_pts = [[0, 0], [0, 1], [1, 0]]
    fakes.append(("right_isosceles_triangle", {"points": tri_pts}))

    # Fake 4: Point placed on an obstacle cell (weight == 0)
    obs = None
    for x in range(N):
        for y in range(N):
            if weights[x][y] == 0:
                obs = [x, y]
                break
        if obs is not None:
            break
    if obs is not None:
        fakes.append(("obstacle_cell_placement", {"points": [obs]}))
    else:
        fakes.append(("out_of_bounds_point", {"points": [[N, 0]]}))

    return fakes
