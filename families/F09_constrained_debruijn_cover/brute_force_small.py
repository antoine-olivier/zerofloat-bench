"""Exact exhaustive brute-force solver on small sizes (L=8, sigma=2) for F09_constrained_debruijn_cover."""

from __future__ import annotations

import itertools
from typing import Any

from families.F09_constrained_debruijn_cover.generator import generate
from families.F09_constrained_debruijn_cover.verifier_a import verify as verify_a
from families.F09_constrained_debruijn_cover.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    L = instance["L"]
    sigma = instance["sigma"]
    if sigma ** L > 2048:
        raise ValueError("brute_force is intended for sigma^L <= 2048")

    best_score = -1
    best_word: list[int] = []
    checked = 0
    valid_count = 0

    for length in range(L + 1):
        for w in itertools.product(range(sigma), repeat=length):
            sub = {"word": list(w)}
            ra = verify_a(instance, sub)
            rb = verify_b(instance, sub)
            assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
                f"Divergence on {w}: A={ra} B={rb}"
            )
            checked += 1
            if ra["valid"]:
                valid_count += 1
                sc = ra["score"]["num"]
                if sc > best_score:
                    best_score = sc
                    best_word = list(w)

    return {
        "L": L,
        "sigma": sigma,
        "checked": checked,
        "valid_count": valid_count,
        "best_score": {"num": best_score, "den": 1},
        "best_submission": {"word": best_word},
    }


if __name__ == "__main__":
    inst = generate(seed=909, size=8)
    print(brute_force(inst))
