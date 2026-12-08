"""Honest naive single-flip hill-climbing baseline for F08_littlewood_l4_merit."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from common.prng import DetRNG
from families.F08_littlewood_l4_merit.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    rng = DetRNG("F08_baseline", instance["seed"] + 43)
    coeffs = [1 if rng.randrange(2) == 0 else -1 for _ in range(n)]
    res = verify(instance, {"coeffs": coeffs})
    best = Fraction(res["score"]["num"], res["score"]["den"])

    for _ in range(4):
        improved = False
        for i in range(n):
            old = coeffs[i]
            best_c = old
            for cand in (-1, 0, 1):
                if cand == old:
                    continue
                coeffs[i] = cand
                r = verify(instance, {"coeffs": coeffs})
                if r["valid"]:
                    sc = Fraction(r["score"]["num"], r["score"]["den"])
                    if sc < best:
                        best = sc
                        best_c = cand
                        improved = True
            coeffs[i] = best_c
        if not improved:
            break

    return {"coeffs": coeffs}
