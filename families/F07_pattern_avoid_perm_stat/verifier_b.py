"""Independent verifier (Verifier B) for F07_pattern_avoid_perm_stat.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Explicit itertools.combinations rank-standardization check.
"""

from __future__ import annotations

import itertools
from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["perm"]:
        return _fail("invalid submission schema")
    perm = submission["perm"]
    n = instance["n"]
    if type(perm) is not list or len(perm) != n:
        return _fail("perm length/type mismatch")

    for x in perm:
        if type(x) is not int:
            return _fail("non-int element in perm")
    if sorted(perm) != list(range(n)):
        return _fail("perm is not a bijection on 0..n-1")

    forb_tuples = {tuple(p) for p in instance["forbidden_patterns"]}
    for sub in itertools.combinations(perm, 4):
        s = sorted(sub)
        rank = (s.index(sub[0]), s.index(sub[1]), s.index(sub[2]), s.index(sub[3]))
        if rank in forb_tuples:
            return _fail(f"forbidden pattern {rank} detected")

    R = instance["reward_matrix"]
    B = instance["peak_bonus"]
    total = 0
    for idx in range(n):
        total += R[idx][perm[idx]]
    for idx in range(1, n - 1):
        if perm[idx] > perm[idx - 1] and perm[idx] > perm[idx + 1]:
            total += B

    return {"valid": True, "score": {"num": total, "den": 1}, "reason": "ok"}
