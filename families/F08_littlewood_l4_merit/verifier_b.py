"""Independent verifier (Verifier B) for F08_littlewood_l4_merit.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Full Laurent polynomial multiplication P(z) * P(z^{-1}) + manual math.gcd reduction.
"""

from __future__ import annotations

import math
from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["coeffs"]:
        return _fail("invalid submission schema")
    coeffs = submission["coeffs"]
    n = instance["n"]
    min_nnz = instance["min_nnz"]
    lag_weights = instance["lag_weights"]

    if type(coeffs) is not list or len(coeffs) != n:
        return _fail("coeffs length/type mismatch")

    nnz = 0
    for c in coeffs:
        if type(c) is not int or c < -1 or c > 1:
            return _fail("invalid coefficient")
        if c != 0:
            nnz += 1

    if nnz < min_nnz:
        return _fail("insufficient non-zero coefficients")

    # Multiply P(z) by z^{n-1} P(z^{-1}), i.e., convolve coeffs with reversed coeffs
    rev = coeffs[::-1]
    prod = [0] * (2 * n - 1)
    for i in range(n):
        ai = coeffs[i]
        if ai == 0:
            continue
        for j in range(n):
            prod[i + j] += ai * rev[j]

    # Center term prod[n - 1] equals sum a_i^2 == nnz
    center = prod[n - 1]
    assert center == nnz

    num = 0
    for idx in range(2 * n - 1):
        lag = abs(idx - (n - 1))
        if lag == 0:
            continue
        num += lag_weights[lag - 1] * prod[idx] * prod[idx]

    den = center * center
    g = math.gcd(num, den)
    return {"valid": True, "score": {"num": num // g, "den": den // g}, "reason": "ok"}
