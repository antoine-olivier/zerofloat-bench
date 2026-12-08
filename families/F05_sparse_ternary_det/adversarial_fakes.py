"""Adversarial fake submissions for F05_sparse_ternary_det (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    n = instance["n"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection (True == 1, False == 0)
    mat_bool = [[True if i == j else False for j in range(n)] for i in range(n)]
    fakes.append(("bool_injection", {"matrix": mat_bool}))

    # Fake 2: Entry outside {-1, 0, 1} (diagonal 2 gives det=2^n!)
    mat_two = [[2 if i == j else 0 for j in range(n)] for i in range(n)]
    fakes.append(("entry_out_of_ternary_set", {"matrix": mat_two}))

    # Fake 3: Non-zero entry placed on a forbidden mask cell
    fi, fj = instance["forbidden_zeros"][0]
    mat_forb = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    mat_forb[fi][fj] = 1
    fakes.append(("forbidden_mask_violation", {"matrix": mat_forb}))

    # Fake 4: Exceeds max_nnz sparsity budget (fill all allowed cells with 1)
    forb = {(p[0], p[1]) for p in instance["forbidden_zeros"]}
    mat_dense = [[0 if (i, j) in forb else 1 for j in range(n)] for i in range(n)]
    if sum(1 for i in range(n) for j in range(n) if mat_dense[i][j] != 0) > instance["max_nnz"]:
        fakes.append(("sparsity_budget_overflow", {"matrix": mat_dense}))

    return fakes
