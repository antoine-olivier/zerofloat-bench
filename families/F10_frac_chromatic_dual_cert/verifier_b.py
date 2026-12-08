"""Independent verifier (Verifier B) for F10_frac_chromatic_dual_cert.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Adjacency matrix + LCM common-denominator pure BigInt coverage verification.
"""

from __future__ import annotations

import math
from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["classes"]:
        return _fail("invalid submission schema")
    classes = submission["classes"]
    if type(classes) is not list:
        return _fail("classes must be list")

    n = instance["n"]
    max_sets = instance["max_sets"]
    max_den = instance["max_den"]
    max_num = instance["max_num"]
    vweights = instance["vertex_weights"]

    if len(classes) == 0 or len(classes) > max_sets:
        return _fail("classes count out of range")

    adj_mat = [[0] * n for _ in range(n)]
    for e in instance["edges"]:
        adj_mat[e[0]][e[1]] = 1
        adj_mat[e[1]][e[0]] = 1

    parsed: list[tuple[tuple[int, ...], int, int]] = []
    seen: set[tuple[int, ...]] = set()
    common_den = 1

    for entry in classes:
        if type(entry) is not dict or set(entry.keys()) != {"set", "weight"}:
            return _fail("malformed class entry")
        iset = entry["set"]
        wt = entry["weight"]
        if type(iset) is not list or len(iset) == 0 or len(iset) > n:
            return _fail("invalid independent set")
        for idx, v in enumerate(iset):
            if type(v) is not int or v < 0 or v >= n:
                return _fail("invalid vertex")
            if idx > 0 and v <= iset[idx - 1]:
                return _fail("set not strictly sorted")
        tup = tuple(iset)
        if tup in seen:
            return _fail("duplicate set")
        seen.add(tup)

        for i in range(len(iset)):
            for j in range(i + 1, len(iset)):
                if adj_mat[iset[i]][iset[j]]:
                    return _fail("set contains an edge")

        if type(wt) is not list or len(wt) != 2:
            return _fail("invalid weight format")
        num, den = wt[0], wt[1]
        if type(num) is not int or type(den) is not int:
            return _fail("non-int weight")
        if num <= 0 or num > max_num or den <= 0 or den > max_den:
            return _fail("weight out of bounds")
        if math.gcd(num, den) != 1:
            return _fail("weight not in lowest terms")

        common_den = math.lcm(common_den, den)
        parsed.append((tup, num, den))

    # Pure integer arithmetic after clearing denominators by common_den
    cov_scaled = [0] * n
    total_scaled = 0
    for tup, num, den in parsed:
        mul = common_den // den
        w_scaled = num * mul
        total_scaled += w_scaled
        for v in tup:
            cov_scaled[v] += w_scaled

    for v in range(n):
        if cov_scaled[v] < vweights[v] * common_den:
            return _fail(f"vertex {v} coverage insufficient")

    g = math.gcd(total_scaled, common_den)
    return {
        "valid": True,
        "score": {"num": total_scaled // g, "den": common_den // g},
        "reason": "ok",
    }
