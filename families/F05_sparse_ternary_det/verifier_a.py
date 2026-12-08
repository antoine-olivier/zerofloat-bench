"""Primary verifier (Verifier A) for F05_sparse_ternary_det.

100% Python stdlib, exact BigInt arithmetic, zero floats, fail-closed.
Algorithm: Exact Bareiss fraction-free Gaussian elimination in pure Python int.
"""

from __future__ import annotations

from typing import Any

from common.score import is_strict_int, make_result


def _bareiss_det(mat: list[list[int]]) -> int:
    n = len(mat)
    a = [row[:] for row in mat]
    sign = 1
    prev_pivot = 1

    for k in range(n - 1):
        if a[k][k] == 0:
            swap_row = -1
            for r in range(k + 1, n):
                if a[r][k] != 0:
                    swap_row = r
                    break
            if swap_row == -1:
                return 0
            a[k], a[swap_row] = a[swap_row], a[k]
            sign = -sign

        pivot = a[k][k]
        for i in range(k + 1, n):
            aik = a[i][k]
            for j in range(k + 1, n):
                num = pivot * a[i][j] - aik * a[k][j]
                # Bareiss guarantees exact divisibility by prev_pivot
                a[i][j] = num // prev_pivot
            a[i][k] = 0
        prev_pivot = pivot

    return sign * a[n - 1][n - 1]


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"matrix"}:
        return make_result(False, reason="submission must have exact key {'matrix'}")

    mat = submission["matrix"]
    n = instance["n"]
    if type(mat) is not list or len(mat) != n:
        return make_result(False, reason=f"'matrix' must be a list of {n} rows")

    forb_set = {(pos[0], pos[1]) for pos in instance["forbidden_zeros"]}
    max_nnz = instance["max_nnz"]
    nnz = 0

    for i, row in enumerate(mat):
        if type(row) is not list or len(row) != n:
            return make_result(False, reason=f"row {i} must be a list of length {n}")
        for j, val in enumerate(row):
            if not is_strict_int(val):
                return make_result(False, reason=f"matrix[{i}][{j}] must be strict int")
            if val not in (-1, 0, 1):
                return make_result(False, reason=f"matrix[{i}][{j}]={val} not in {{-1,0,1}}")
            if val != 0:
                if (i, j) in forb_set:
                    return make_result(False, reason=f"forbidden non-zero at ({i},{j})")
                nnz += 1

    if nnz > max_nnz:
        return make_result(False, reason=f"nnz={nnz} exceeds max_nnz={max_nnz}")

    det = _bareiss_det(mat)
    return make_result(True, abs(det))
