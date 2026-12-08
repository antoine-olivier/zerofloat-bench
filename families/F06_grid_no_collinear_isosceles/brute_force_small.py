"""Exact branch-and-bound brute-force solver on small grid (N=4) for F06_grid_no_collinear_isosceles."""

from __future__ import annotations

from typing import Any

from families.F06_grid_no_collinear_isosceles.generator import generate
from families.F06_grid_no_collinear_isosceles.verifier_a import verify as verify_a
from families.F06_grid_no_collinear_isosceles.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    N = instance["N"]
    if N > 4:
        raise ValueError("brute_force is intended for N <= 4")

    weights = instance["weights"]
    cells = [(x, y) for x in range(N) for y in range(N) if weights[x][y] > 0]
    suffix_max = [0] * (len(cells) + 1)
    for i in range(len(cells) - 1, -1, -1):
        suffix_max[i] = suffix_max[i + 1] + weights[cells[i][0]][cells[i][1]]

    best_score = -1
    best_pts: list[list[int]] = []
    checked = 0

    def dfs(idx: int, chosen: list[list[int]], cur_score: int) -> None:
        nonlocal best_score, best_pts, checked
        if cur_score + suffix_max[idx] <= best_score:
            return
        if idx == len(cells):
            if cur_score > best_score:
                best_score = cur_score
                best_pts = [list(p) for p in chosen]
            return
        # Branch 1: include cells[idx] if valid
        x, y = cells[idx]
        trial = chosen + [[x, y]]
        sub = {"points": trial}
        ra = verify_a(instance, sub)
        rb = verify_b(instance, sub)
        assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
            f"Divergence on {trial}: A={ra} B={rb}"
        )
        checked += 1
        if ra["valid"]:
            dfs(idx + 1, trial, cur_score + weights[x][y])
        # Branch 2: exclude cells[idx]
        dfs(idx + 1, chosen, cur_score)

    dfs(0, [], 0)
    return {
        "N": N,
        "checked": checked,
        "best_score": {"num": best_score, "den": 1},
        "best_submission": {"points": best_pts},
    }


if __name__ == "__main__":
    inst = generate(seed=606, size=4)
    print(brute_force(inst))
