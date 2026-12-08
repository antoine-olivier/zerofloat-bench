"""Exact exhaustive brute-force solver on small sizes (n=3) for F05_sparse_ternary_det."""

from __future__ import annotations

import itertools
from typing import Any

from families.F05_sparse_ternary_det.generator import generate
from families.F05_sparse_ternary_det.verifier_a import verify as verify_a
from families.F05_sparse_ternary_det.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    if n > 3:
        raise ValueError("brute_force is intended for n == 3")

    forb = {(p[0], p[1]) for p in instance["forbidden_zeros"]}
    free_cells = [(i, j) for i in range(n) for j in range(n) if (i, j) not in forb]

    best_score = -1
    best_mat: list[list[int]] = []
    checked = 0
    valid_count = 0

    for vals in itertools.product((-1, 0, 1), repeat=len(free_cells)):
        mat = [[0] * n for _ in range(n)]
        for (i, j), v in zip(free_cells, vals):
            mat[i][j] = v
        sub = {"matrix": mat}
        ra = verify_a(instance, sub)
        rb = verify_b(instance, sub)
        assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
            f"Divergence on {mat}: A={ra} B={rb}"
        )
        checked += 1
        if ra["valid"]:
            valid_count += 1
            sc = ra["score"]["num"]
            if sc > best_score:
                best_score = sc
                best_mat = mat

    return {
        "n": n,
        "checked": checked,
        "valid_count": valid_count,
        "best_score": {"num": best_score, "den": 1},
        "best_submission": {"matrix": best_mat},
    }


if __name__ == "__main__":
    inst = generate(seed=505, size=3)
    print(brute_force(inst))
