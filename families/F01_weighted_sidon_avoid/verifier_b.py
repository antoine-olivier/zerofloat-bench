"""Independent verifier (Verifier B) for F01_weighted_sidon_avoid.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Direct tuple enumeration + sorted-list pair collision detection.
"""

from __future__ import annotations

from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["elements"]:
        return _fail("invalid submission schema")

    elems = submission["elements"]
    if type(elems) is not list:
        return _fail("elements is not a list")

    N = instance["N"]
    weights = instance["weights"]
    if len(elems) > N:
        return _fail("elements length exceeds N")

    for idx, val in enumerate(elems):
        if type(val) is not int:
            return _fail("non-int element")
        if val < 0 or val >= N:
            return _fail("element out of range")
        if idx > 0 and val <= elems[idx - 1]:
            return _fail("elements not strictly increasing")

    m = len(elems)

    # Independent 3-term check via explicit triple scan with binary search?
    # Even simpler and independent: direct nested loops over distinct triples if small,
    # or sorted two-pointer for a*x + b*y == (a+b)*z.
    # Let's use sorted two-pointer for each z! O(m^2) and completely distinct from hash-set.
    for rule in instance["forbidden_3term"]:
        a, b = rule[0], rule[1]
        ab = a + b
        for iz in range(m):
            z = elems[iz]
            target = ab * z
            # Find x != y, x != z, y != z with a*x + b*y == target
            ix = 0
            iy = m - 1
            while ix < m and iy >= 0:
                val = a * elems[ix] + b * elems[iy]
                if val == target:
                    if ix != iy and ix != iz and iy != iz:
                        return _fail(f"3-term rule ({a},{b}) violated at ({elems[ix]},{elems[iy]},{z})")
                    # Advance both or one carefully: since strictly increasing, any other match
                    # for this ix has unique iy, so advance ix and decrement iy
                    ix += 1
                    iy -= 1
                elif val < target:
                    ix += 1
                else:
                    iy -= 1

    # Independent 4-term check via generating all canonical pairs and sorting by linear value
    for rule in instance["forbidden_sidon"]:
        p, q = rule[0], rule[1]
        pairs: list[tuple[int, int, int]] = []
        if p == q:
            for i in range(m):
                for j in range(i, m):
                    pairs.append((p * elems[i] + q * elems[j], elems[i], elems[j]))
        else:
            for i in range(m):
                for j in range(m):
                    pairs.append((p * elems[i] + q * elems[j], elems[i], elems[j]))
        pairs.sort(key=lambda t: t[0])
        for k in range(1, len(pairs)):
            if pairs[k][0] == pairs[k - 1][0]:
                return _fail(f"4-term rule ({p},{q}) violated at sum {pairs[k][0]}")

    score = 0
    for x in elems:
        score += weights[x]
    return {"valid": True, "score": {"num": score, "den": 1}, "reason": "ok"}
