"""Exact exhaustive brute-force solver on small sizes (n=6, 729 ternary vectors) for F08_littlewood_l4_merit."""

from __future__ import annotations

import itertools
from fractions import Fraction
from typing import Any

from families.F08_littlewood_l4_merit.generator import generate
from families.F08_littlewood_l4_merit.verifier_a import verify as verify_a
from families.F08_littlewood_l4_merit.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    n = instance["n"]
    if n > 7:
        raise ValueError("brute_force is intended for n <= 7")

    best_score: Fraction | None = None
    best_coeffs: list[int] = []
    checked = 0
    valid_count = 0

    for vec in itertools.product((-1, 0, 1), repeat=n):
        sub = {"coeffs": list(vec)}
        ra = verify_a(instance, sub)
        rb = verify_b(instance, sub)
        assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
            f"Divergence on {vec}: A={ra} B={rb}"
        )
        checked += 1
        if ra["valid"]:
            valid_count += 1
            sc = Fraction(ra["score"]["num"], ra["score"]["den"])
            if best_score is None or sc < best_score:
                best_score = sc
                best_coeffs = list(vec)

    assert best_score is not None
    return {
        "n": n,
        "checked": checked,
        "valid_count": valid_count,
        "best_score": {"num": best_score.numerator, "den": best_score.denominator},
        "best_submission": {"coeffs": best_coeffs},
    }


if __name__ == "__main__":
    inst = generate(seed=808, size=6)
    print(brute_force(inst))
