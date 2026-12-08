"""Independent verifier (Verifier B) for F04_autocorr_diff_base.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Explicit per-diagonal sum_{i} a[i]*a[s-i] + math.gcd manual reduction.
"""

from __future__ import annotations

import math
from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["seq"]:
        return _fail("invalid submission schema")
    seq = submission["seq"]
    n = instance["n"]
    max_entry = instance["max_entry"]
    weights = instance["weights"]

    if type(seq) is not list or len(seq) != n:
        return _fail("seq length/type mismatch")

    s_sum = 0
    for x in seq:
        if type(x) is not int:
            return _fail("non-int entry")
        if x < 0 or x > max_entry:
            return _fail("entry out of bounds")
        s_sum += x

    if s_sum == 0:
        return _fail("zero vector forbidden")

    peak = -1
    for s in range(2 * n - 1):
        lo = 0 if s < n else s - n + 1
        hi = s if s < n else n - 1
        c_s = 0
        for i in range(lo, hi + 1):
            c_s += seq[i] * seq[s - i]
        w_c = weights[s] * c_s
        if w_c > peak:
            peak = w_c

    denom = s_sum * s_sum
    g = math.gcd(peak, denom)
    return {"valid": True, "score": {"num": peak // g, "den": denom // g}, "reason": "ok"}
