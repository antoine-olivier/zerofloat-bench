"""Primary verifier (Verifier A) for F10_frac_chromatic_dual_cert.

100% Python stdlib, exact BigInt / Fraction arithmetic, zero floats, fail-closed.
Algorithm: Adjacency-set independence check + exact fractions.Fraction vertex coverage.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"classes"}:
        return make_result(False, reason="submission must have exact key {'classes'}")

    classes = submission["classes"]
    if type(classes) is not list:
        return make_result(False, reason="'classes' must be a list")

    n = instance["n"]
    max_sets = instance["max_sets"]
    max_den = instance["max_den"]
    max_num = instance["max_num"]
    vweights = instance["vertex_weights"]

    if len(classes) == 0 or len(classes) > max_sets:
        return make_result(False, reason=f"classes count must be in [1, {max_sets}]")

    adj: list[set[int]] = [set() for _ in range(n)]
    for u, v in instance["edges"]:
        adj[u].add(v)
        adj[v].add(u)

    coverage = [Fraction(0, 1) for _ in range(n)]
    total_cost = Fraction(0, 1)
    seen_sets: set[tuple[int, ...]] = set()

    for idx, entry in enumerate(classes):
        if type(entry) is not dict or set(entry.keys()) != {"set", "weight"}:
            return make_result(False, reason=f"class {idx} must have exact keys {{'set','weight'}}")

        iset = entry["set"]
        wt = entry["weight"]
        if type(iset) is not list or len(iset) == 0 or len(iset) > n:
            return make_result(False, reason=f"class {idx} 'set' must be non-empty list of <= {n} vertices")

        prev = -1
        for v in iset:
            if not is_strict_int(v) or v < 0 or v >= n:
                return make_result(False, reason=f"class {idx} has invalid vertex {v!r}")
            if v <= prev:
                return make_result(False, reason=f"class {idx} 'set' must be strictly increasing")
            prev = v

        tup = tuple(iset)
        if tup in seen_sets:
            return make_result(False, reason=f"duplicate independent set at class {idx}")
        seen_sets.add(tup)

        # Independence check
        for i in range(len(iset)):
            u = iset[i]
            au = adj[u]
            for j in range(i + 1, len(iset)):
                if iset[j] in au:
                    return make_result(False, reason=f"class {idx} not independent: edge ({u},{iset[j]})")

        if type(wt) is not list or len(wt) != 2:
            return make_result(False, reason=f"class {idx} 'weight' must be [num, den]")
        num, den = wt[0], wt[1]
        if not (is_strict_int(num) and is_strict_int(den)):
            return make_result(False, reason=f"class {idx} weight must be strict ints")
        if num <= 0 or num > max_num or den <= 0 or den > max_den:
            return make_result(False, reason=f"class {idx} weight [{num},{den}] out of bounds")
        if math.gcd(num, den) != 1:
            return make_result(False, reason=f"class {idx} weight [{num},{den}] not reduced")

        frac = Fraction(num, den)
        total_cost += frac
        for v in iset:
            coverage[v] += frac

    for v in range(n):
        if coverage[v] < vweights[v]:
            return make_result(
                False,
                reason=f"vertex {v} under-covered: {coverage[v]} < {vweights[v]}",
            )

    return make_result(True, total_cost)
