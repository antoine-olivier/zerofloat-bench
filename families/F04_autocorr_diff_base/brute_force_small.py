"""Exact exhaustive search over bounded compositions (n=4, sum<=8) for F04_autocorr_diff_base."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from families.F04_autocorr_diff_base.generator import generate
from families.F04_autocorr_diff_base.verifier_a import verify as verify_a
from families.F04_autocorr_diff_base.verifier_b import verify as verify_b


def _compositions(n: int, total: int):
    if n == 1:
        yield [total]
        return
    for x in range(total + 1):
        for rest in _compositions(n - 1, total - x):
            yield [x] + rest


def brute_force(instance: dict[str, Any], max_sum: int = 8) -> dict[str, Any]:
    n = instance["n"]
    if n > 5:
        raise ValueError("brute_force is intended for n <= 5")

    best_score: Fraction | None = None
    best_seq: list[int] = []
    checked = 0

    for s in range(1, max_sum + 1):
        for seq in _compositions(n, s):
            sub = {"seq": seq}
            ra = verify_a(instance, sub)
            rb = verify_b(instance, sub)
            assert ra["valid"] and rb["valid"] and ra["score"] == rb["score"], (
                f"Divergence on {seq}: A={ra} B={rb}"
            )
            checked += 1
            sc = Fraction(ra["score"]["num"], ra["score"]["den"])
            if best_score is None or sc < best_score:
                best_score = sc
                best_seq = seq

    # Verify exact scale invariance on best_seq
    scaled = {"seq": [7 * x for x in best_seq]}
    assert verify_a(instance, scaled)["score"] == verify_a(instance, {"seq": best_seq})["score"]
    assert verify_b(instance, scaled)["score"] == verify_b(instance, {"seq": best_seq})["score"]

    assert best_score is not None
    return {
        "n": n,
        "max_sum": max_sum,
        "checked": checked,
        "best_score": {"num": best_score.numerator, "den": best_score.denominator},
        "best_submission": {"seq": best_seq},
    }


if __name__ == "__main__":
    inst = generate(seed=404, size=4)
    print(brute_force(inst))
