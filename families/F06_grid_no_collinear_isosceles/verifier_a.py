"""Primary verifier (Verifier A) for F06_grid_no_collinear_isosceles.

100% Python stdlib, exact int arithmetic, zero floats, fail-closed.
Algorithm: Anchor-point O(k^2) reduced-slope & squared-distance / 90-deg rotation hash checks.
"""

from __future__ import annotations

import math
from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"points"}:
        return make_result(False, reason="submission must have exact key {'points'}")

    pts_raw = submission["points"]
    if type(pts_raw) is not list:
        return make_result(False, reason="'points' must be a list")

    N = instance["N"]
    weights = instance["weights"]
    mode = instance["triangle_mode"]

    # Pigeonhole bound: no 3 collinear implies <= 2*N points
    if len(pts_raw) > 2 * N:
        return make_result(False, reason=f"more than 2N={2 * N} points necessarily has 3 collinear")

    pts: list[tuple[int, int]] = []
    prev: tuple[int, int] | None = None
    total = 0

    for idx, p in enumerate(pts_raw):
        if type(p) is not list or len(p) != 2:
            return make_result(False, reason=f"point {idx} must be [x, y]")
        x, y = p[0], p[1]
        if not (is_strict_int(x) and is_strict_int(y)):
            return make_result(False, reason=f"point {idx} coordinates must be strict ints")
        if not (0 <= x < N and 0 <= y < N):
            return make_result(False, reason=f"point {idx} ({x},{y}) out of grid [0,{N - 1}]")
        if weights[x][y] <= 0:
            return make_result(False, reason=f"point {idx} ({x},{y}) lies on obstacle cell")
        tup = (x, y)
        if prev is not None and tup <= prev:
            return make_result(False, reason="points must be strictly lexicographically increasing")
        prev = tup
        pts.append(tup)
        total += weights[x][y]

    pt_set = set(pts)
    k = len(pts)

    # Check collinearity + triangle constraint anchored at each point p_i
    for i in range(k):
        xi, yi = pts[i]
        slopes: set[tuple[int, int]] = set()
        dists: set[int] = set()
        for j in range(k):
            if i == j:
                continue
            dx = pts[j][0] - xi
            dy = pts[j][1] - yi
            # Canonical undirected slope (sign normalized so first non-zero coord > 0)
            g = math.gcd(abs(dx), abs(dy))
            sx, sy = dx // g, dy // g
            if sx < 0 or (sx == 0 and sy < 0):
                sx, sy = -sx, -sy
            if (sx, sy) in slopes:
                return make_result(False, reason=f"collinear triple through ({xi},{yi})")
            slopes.add((sx, sy))

            if mode == "no_isosceles":
                d2 = dx * dx + dy * dy
                if d2 in dists:
                    return make_result(False, reason=f"isosceles triangle apex at ({xi},{yi})")
                dists.add(d2)
            elif mode == "no_right_isosceles":
                # Right-angle vertex at (xi, yi): rotated vector (-dy, dx) or (dy, -dx)
                if (xi - dy, yi + dx) in pt_set or (xi + dy, yi - dx) in pt_set:
                    return make_result(False, reason=f"right isosceles triangle at ({xi},{yi})")
            else:
                raise ValueError(f"Unknown triangle_mode {mode}")

    return make_result(True, total)
