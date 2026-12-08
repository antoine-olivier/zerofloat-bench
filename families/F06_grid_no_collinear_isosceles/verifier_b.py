"""Independent verifier (Verifier B) for F06_grid_no_collinear_isosceles.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Direct O(k^3) triple enumeration using exact cross-product and sorted squared side lengths.
"""

from __future__ import annotations

from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["points"]:
        return _fail("invalid submission schema")
    pts = submission["points"]
    if type(pts) is not list:
        return _fail("points must be a list")

    N = instance["N"]
    weights = instance["weights"]
    mode = instance["triangle_mode"]

    if len(pts) > 2 * N:
        return _fail("exceeds 2N collinearity bound")

    score = 0
    for i, p in enumerate(pts):
        if type(p) is not list or len(p) != 2:
            return _fail("invalid point format")
        x, y = p[0], p[1]
        if type(x) is not int or type(y) is not int:
            return _fail("non-int coordinate")
        if x < 0 or x >= N or y < 0 or y >= N:
            return _fail("coordinate out of grid")
        if weights[x][y] <= 0:
            return _fail("point on obstacle")
        if i > 0 and (x, y) <= (pts[i - 1][0], pts[i - 1][1]):
            return _fail("points not strictly sorted")
        score += weights[x][y]

    k = len(pts)
    for a in range(k):
        xa, ya = pts[a]
        for b in range(a + 1, k):
            xb, yb = pts[b]
            d_ab = (xb - xa) * (xb - xa) + (yb - ya) * (yb - ya)
            for c in range(b + 1, k):
                xc, yc = pts[c]
                # Cross product == 0 iff collinear
                if (xb - xa) * (yc - ya) == (yb - ya) * (xc - xa):
                    return _fail("collinear triple found")
                d_ac = (xc - xa) * (xc - xa) + (yc - ya) * (yc - ya)
                d_bc = (xc - xb) * (xc - xb) + (yc - yb) * (yc - yb)
                s1, s2, s3 = sorted((d_ab, d_ac, d_bc))
                if mode == "no_isosceles":
                    if s1 == s2 or s2 == s3:
                        return _fail("isosceles triple found")
                elif mode == "no_right_isosceles":
                    if s1 == s2 and s3 == 2 * s1:
                        return _fail("right isosceles triple found")
                else:
                    raise ValueError(f"Unknown mode {mode}")

    return {"valid": True, "score": {"num": score, "den": 1}, "reason": "ok"}
