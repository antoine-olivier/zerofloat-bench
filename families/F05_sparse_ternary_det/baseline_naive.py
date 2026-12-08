"""Honest naive greedy hill-climbing baseline for F05_sparse_ternary_det."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG
from families.F05_sparse_ternary_det.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    forb = {(p[0], p[1]) for p in instance["forbidden_zeros"]}
    max_nnz = instance["max_nnz"]

    # Start from identity matrix (always valid, det=1)
    mat = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    nnz = n
    best = 1
    rng = DetRNG("F05_baseline", instance["seed"] + 19)

    allowed = [(i, j) for i in range(n) for j in range(n) if (i, j) not in forb]
    for _ in range(3):
        rng.shuffle(allowed)
        for i, j in allowed:
            old = mat[i][j]
            best_val = old
            for cand in (-1, 0, 1):
                if cand == old:
                    continue
                new_nnz = nnz + (1 if cand != 0 else 0) - (1 if old != 0 else 0)
                if new_nnz > max_nnz:
                    continue
                mat[i][j] = cand
                res = verify(instance, {"matrix": mat})
                if res["valid"] and res["score"]["num"] > best:
                    best = res["score"]["num"]
                    best_val = cand
            if best_val != old:
                nnz += (1 if best_val != 0 else 0) - (1 if old != 0 else 0)
            mat[i][j] = best_val

    return {"matrix": mat}
