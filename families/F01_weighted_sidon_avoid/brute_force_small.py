"""Exact exhaustive brute-force solver on small sizes for F01_weighted_sidon_avoid."""

from __future__ import annotations

from typing import Any

from families.F01_weighted_sidon_avoid.generator import generate
from families.F01_weighted_sidon_avoid.verifier_a import verify as verify_a
from families.F01_weighted_sidon_avoid.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    N = instance["N"]
    if N > 14:
        raise ValueError("brute_force is intended for N <= 14")

    best_score = -1
    best_elems: list[int] = []
    checked = 0
    valid_count = 0

    for mask in range(1 << N):
        elems = [i for i in range(N) if (mask >> i) & 1]
        sub = {"elements": elems}
        ra = verify_a(instance, sub)
        rb = verify_b(instance, sub)
        assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
            f"Divergence on {elems}: A={ra} B={rb}"
        )
        checked += 1
        if ra["valid"]:
            valid_count += 1
            sc = ra["score"]["num"]
            if sc > best_score:
                best_score = sc
                best_elems = elems

    return {
        "N": N,
        "checked": checked,
        "valid_count": valid_count,
        "best_score": {"num": best_score, "den": 1},
        "best_submission": {"elements": best_elems},
    }


if __name__ == "__main__":
    inst = generate(seed=101, size=10)
    print(brute_force(inst))
