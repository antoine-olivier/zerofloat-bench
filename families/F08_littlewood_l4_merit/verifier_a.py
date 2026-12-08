"""Primary verifier (Verifier A) for F08_littlewood_l4_merit.

100% Python stdlib, exact BigInt / Fraction arithmetic, zero floats, fail-closed.
Algorithm: Direct lag autocorrelation C_k + fractions.Fraction reduction.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"coeffs"}:
        return make_result(False, reason="submission must have exact key {'coeffs'}")

    coeffs = submission["coeffs"]
    n = instance["n"]
    min_nnz = instance["min_nnz"]
    lag_weights = instance["lag_weights"]

    if type(coeffs) is not list or len(coeffs) != n:
        return make_result(False, reason=f"'coeffs' must be a list of length {n}")

    energy = 0
    for idx, c in enumerate(coeffs):
        if not is_strict_int(c):
            return make_result(False, reason=f"coeffs[{idx}] must be strict int")
        if c not in (-1, 0, 1):
            return make_result(False, reason=f"coeffs[{idx}]={c} not in {{-1, 0, 1}}")
        energy += c * c

    if energy < min_nnz:
        return make_result(False, reason=f"nnz={energy} < min_nnz={min_nnz}")

    weighted_sidelobe = 0
    for k in range(1, n):
        ck = 0
        for j in range(n - k):
            ck += coeffs[j] * coeffs[j + k]
        weighted_sidelobe += lag_weights[k - 1] * ck * ck

    score = Fraction(2 * weighted_sidelobe, energy * energy)
    return make_result(True, score)
