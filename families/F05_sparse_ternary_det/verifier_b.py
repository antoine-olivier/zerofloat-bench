"""Independent verifier (Verifier B) for F05_sparse_ternary_det.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Exact fractions.Fraction Gaussian elimination with pivoting.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def _fraction_det(mat: list[list[int]]) -> int:
    n = len(mat)
    a = [[Fraction(x) for x in row] for row in mat]
    det = Fraction(1)
    for k in range(n):
        piv = -1
        for r in range(k, n):
            if a[r][k] != 0:
                piv = r
                break
        if piv == -1:
            return 0
        if piv != k:
            a[k], a[piv] = a[piv], a[k]
            det = -det
        piv_val = a[k][k]
        det *= piv_val
        for i in range(k + 1, n):
            if a[i][k] == 0:
                continue
            factor = a[i][k] / piv_val
            for j in range(k + 1, n):
                a[i][j] -= factor * a[k][j]
    assert det.denominator == 1
    return int(det.numerator)


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["matrix"]:
        return _fail("invalid submission schema")
    mat = submission["matrix"]
    n = instance["n"]
    if type(mat) is not list or len(mat) != n:
        return _fail("matrix row count mismatch")

    forb = [[False] * n for _ in range(n)]
    for pos in instance["forbidden_zeros"]:
        forb[pos[0]][pos[1]] = True

    nnz = 0
    for i in range(n):
        row = mat[i]
        if type(row) is not list or len(row) != n:
            return _fail("matrix column count mismatch")
        for j in range(n):
            v = row[j]
            if type(v) is not int or v < -1 or v > 1:
                return _fail("invalid matrix entry")
            if v != 0:
                if forb[i][j]:
                    return _fail("forbidden position non-zero")
                nnz += 1

    if nnz > instance["max_nnz"]:
        return _fail("nnz exceeds budget")

    det = _fraction_det(mat)
    return {"valid": True, "score": {"num": abs(det), "den": 1}, "reason": "ok"}
