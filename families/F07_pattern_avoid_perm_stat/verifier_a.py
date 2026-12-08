"""Primary verifier (Verifier A) for F07_pattern_avoid_perm_stat.

100% Python stdlib, exact int arithmetic, zero floats, fail-closed.
Algorithm: Pruned recursive order-isomorphism matcher for length-4 patterns.
"""

from __future__ import annotations

from typing import Any

from common.score import is_strict_int, make_result


def _contains_pattern_4(perm: list[int], pat: list[int]) -> bool:
    """Fast pruned search for a 4-element subsequence order-isomorphic to pat."""
    n = len(perm)
    p0, p1, p2, p3 = pat
    # Precompute relative signs between pairs in pat
    c01 = p0 < p1
    c02 = p0 < p2
    c12 = p1 < p2
    c03 = p0 < p3
    c13 = p1 < p3
    c23 = p2 < p3

    for i0 in range(n - 3):
        v0 = perm[i0]
        for i1 in range(i0 + 1, n - 2):
            v1 = perm[i1]
            if (v0 < v1) != c01:
                continue
            for i2 in range(i1 + 1, n - 1):
                v2 = perm[i2]
                if (v0 < v2) != c02 or (v1 < v2) != c12:
                    continue
                for i3 in range(i2 + 1, n):
                    v3 = perm[i3]
                    if (v0 < v3) == c03 and (v1 < v3) == c13 and (v2 < v3) == c23:
                        return True
    return False


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"perm"}:
        return make_result(False, reason="submission must have exact key {'perm'}")

    perm = submission["perm"]
    n = instance["n"]
    if type(perm) is not list or len(perm) != n:
        return make_result(False, reason=f"'perm' must be a list of length {n}")

    seen = [False] * n
    for idx, v in enumerate(perm):
        if not is_strict_int(v):
            return make_result(False, reason=f"perm[{idx}] must be strict int")
        if v < 0 or v >= n:
            return make_result(False, reason=f"perm[{idx}]={v} out of range [0,{n - 1}]")
        if seen[v]:
            return make_result(False, reason=f"duplicate value {v} in perm")
        seen[v] = True

    for pat in instance["forbidden_patterns"]:
        if _contains_pattern_4(perm, pat):
            return make_result(False, reason=f"contains forbidden pattern {pat}")

    R = instance["reward_matrix"]
    B = instance["peak_bonus"]
    pos_score = sum(R[i][perm[i]] for i in range(n))
    peaks = sum(1 for i in range(1, n - 1) if perm[i - 1] < perm[i] and perm[i] > perm[i + 1])
    return make_result(True, pos_score + B * peaks)
