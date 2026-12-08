"""Primary verifier (Verifier A) for F01_weighted_sidon_avoid.

100% Python stdlib, exact BigInt arithmetic, zero floats, fail-closed.
Algorithm: Hash-table O(|S|^2) lookup for 3-term and 4-term equations.
"""

from __future__ import annotations

from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"elements"}:
        return make_result(False, reason="submission must have exact key {'elements'}")

    elems = submission["elements"]
    if type(elems) is not list:
        return make_result(False, reason="'elements' must be a list")

    N = instance["N"]
    weights = instance["weights"]
    if len(elems) > N:
        return make_result(False, reason="too many elements")

    prev = -1
    for x in elems:
        if not is_strict_int(x):
            return make_result(False, reason="element must be strict int")
        if x < 0 or x >= N:
            return make_result(False, reason=f"element {x} out of bounds [0, {N - 1}]")
        if x <= prev:
            return make_result(False, reason="elements must be strictly increasing without duplicates")
        prev = x

    elem_set = set(elems)

    # Check 3-term rules: a*x + b*y == (a+b)*z for pairwise distinct x, y, z
    for a, b in instance["forbidden_3term"]:
        s = a + b
        for x in elems:
            ax = a * x
            for y in elems:
                if x == y:
                    continue
                lhs = ax + b * y
                if lhs % s == 0:
                    z = lhs // s
                    if z != x and z != y and z in elem_set:
                        return make_result(
                            False,
                            reason=f"3-term violation ({a},{b}): {a}*{x}+{b}*{y}={s}*{z}",
                        )

    # Check 4-term weighted Sidon rules: p*x + q*y == p*z + q*w
    for p, q in instance["forbidden_sidon"]:
        seen: dict[int, tuple[int, int]] = {}
        symmetric = (p == q)
        for i, x in enumerate(elems):
            start_j = i if symmetric else 0
            for j in range(start_j, len(elems)):
                y = elems[j]
                val = p * x + q * y
                if val in seen:
                    ox, oy = seen[val]
                    return make_result(
                        False,
                        reason=f"4-term Sidon violation ({p},{q}): ({x},{y}) vs ({ox},{oy}) sum={val}",
                    )
                seen[val] = (x, y)

    total = sum(weights[x] for x in elems)
    return make_result(True, total)
