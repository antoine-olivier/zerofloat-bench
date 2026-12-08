"""Honest naive baseline for F04_autocorr_diff_base."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from families.F04_autocorr_diff_base.verifier_a import verify


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    # Start with uniform sequence [10, 10, ..., 10] and do a few coordinate-descent tweaks
    seq = [10] * n
    best_res = verify(instance, {"seq": seq})
    best_score = Fraction(best_res["score"]["num"], best_res["score"]["den"])

    for step in (5, 2, 1):
        improved = True
        rounds = 0
        while improved and rounds < 8:
            improved = False
            rounds += 1
            for i in range(n):
                for delta in (step, -step):
                    nv = seq[i] + delta
                    if nv < 0:
                        continue
                    old = seq[i]
                    seq[i] = nv
                    res = verify(instance, {"seq": seq})
                    if res["valid"]:
                        sc = Fraction(res["score"]["num"], res["score"]["den"])
                        if sc < best_score:
                            best_score = sc
                            improved = True
                            continue
                    seq[i] = old
    return {"seq": seq}
