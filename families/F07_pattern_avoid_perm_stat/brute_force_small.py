"""Exact exhaustive brute-force solver on small sizes (n=6, 720 perms) for F07_pattern_avoid_perm_stat."""

from __future__ import annotations

import itertools
from typing import Any

from families.F07_pattern_avoid_perm_stat.generator import generate
from families.F07_pattern_avoid_perm_stat.verifier_a import verify as verify_a
from families.F07_pattern_avoid_perm_stat.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    if n > 7:
        raise ValueError("brute_force is intended for n <= 7")

    best_score = -1
    best_perm: list[int] = []
    checked = 0
    valid_count = 0

    for p in itertools.permutations(range(n)):
        sub = {"perm": list(p)}
        ra = verify_a(instance, sub)
        rb = verify_b(instance, sub)
        assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
            f"Divergence on {p}: A={ra} B={rb}"
        )
        checked += 1
        if ra["valid"]:
            valid_count += 1
            sc = ra["score"]["num"]
            if sc > best_score:
                best_score = sc
                best_perm = list(p)

    return {
        "n": n,
        "checked": checked,
        "valid_count": valid_count,
        "best_score": {"num": best_score, "den": 1},
        "best_submission": {"perm": best_perm},
    }


if __name__ == "__main__":
    inst = generate(seed=707, size=6)
    print(brute_force(inst))
