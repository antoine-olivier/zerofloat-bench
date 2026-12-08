"""Honest naive swap-hill-climbing baseline for F07_pattern_avoid_perm_stat."""

from __future__ import annotations

from typing import Any

from common.prng import DetRNG
from families.F07_pattern_avoid_perm_stat.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    rng = DetRNG("F07_baseline", instance["seed"] + 31)

    # Pick better of identity and reverse (both guaranteed valid)
    p_id = list(range(n))
    p_rev = list(range(n - 1, -1, -1))
    s_id = verify(instance, {"perm": p_id})["score"]["num"]
    s_rev = verify(instance, {"perm": p_rev})["score"]["num"]
    best_perm = p_id if s_id >= s_rev else p_rev
    best_score = max(s_id, s_rev)

    # Simple random swap hill-climbing
    for _ in range(300):
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            continue
        cand = best_perm[:]
        cand[i], cand[j] = cand[j], cand[i]
        res = verify(instance, {"perm": cand})
        if res["valid"] and res["score"]["num"] > best_score:
            best_score = res["score"]["num"]
            best_perm = cand

    return {"perm": best_perm}
