"""Primary verifier (Verifier A) for F04_autocorr_diff_base.

100% Python stdlib, exact BigInt / Fraction arithmetic, zero floats, fail-closed.
Algorithm: Direct O(n^2) double-loop convolution + fractions.Fraction reduction.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"seq"}:
        return make_result(False, reason="submission must have exact key {'seq'}")

    seq = submission["seq"]
    n = instance["n"]
    max_entry = instance["max_entry"]
    weights = instance["weights"]

    if type(seq) is not list or len(seq) != n:
        return make_result(False, reason=f"'seq' must be a list of length {n}")

    total = 0
    for idx, val in enumerate(seq):
        if not is_strict_int(val):
            return make_result(False, reason=f"seq[{idx}] must be strict int")
        if val < 0 or val > max_entry:
            return make_result(False, reason=f"seq[{idx}]={val} out of bounds [0, {max_entry}]")
        total += val

    if total <= 0:
        return make_result(False, reason="sum(seq) must be >= 1")

    conv = [0] * (2 * n - 1)
    for i in range(n):
        ai = seq[i]
        if ai == 0:
            continue
        for j in range(n):
            conv[i + j] += ai * seq[j]

    peak = 0
    for s in range(2 * n - 1):
        val = weights[s] * conv[s]
        if val > peak:
            peak = val

    score = Fraction(peak, total * total)
    return make_result(True, score)
