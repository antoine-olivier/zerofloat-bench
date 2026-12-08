"""Primary verifier (Verifier A) for F03_lee_parity_code.

100% Python stdlib, exact int arithmetic, zero floats, fail-closed.
Algorithm: Direct pairwise abs-based Lee distance + per-block affine parity check.
"""

from __future__ import annotations

from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"codewords"}:
        return make_result(False, reason="submission must have exact key {'codewords'}")

    words = submission["codewords"]
    if type(words) is not list:
        return make_result(False, reason="'codewords' must be a list")

    L = instance["L"]
    q = instance["q"]
    m = instance["parity_mod"]
    coeffs = instance["block_coeffs"]
    rhs = instance["block_rhs"]
    d_min = instance["d_min"]
    max_cw = instance["max_codewords"]

    if len(words) > max_cw:
        return make_result(False, reason=f"too many codewords (>{max_cw})")

    prev: tuple[int, ...] | None = None
    parsed: list[tuple[int, ...]] = []

    for idx, w in enumerate(words):
        if type(w) is not list or len(w) != L:
            return make_result(False, reason=f"codeword {idx} must be a list of length {L}")
        for x in w:
            if not is_strict_int(x) or x < 0 or x >= q:
                return make_result(False, reason=f"codeword {idx} has invalid symbol {x!r}")
        tup = tuple(w)
        if prev is not None and tup <= prev:
            return make_result(False, reason="codewords must be strictly lexicographically increasing")
        prev = tup

        # Block parity check
        for b in range(L // 2):
            a0, a1 = coeffs[b]
            if (a0 * tup[2 * b] + a1 * tup[2 * b + 1]) % m != rhs[b]:
                return make_result(False, reason=f"codeword {idx} violates block {b} parity")
        parsed.append(tup)

    # Pairwise Lee distance
    n_w = len(parsed)
    for i in range(n_w):
        wi = parsed[i]
        for j in range(i + 1, n_w):
            wj = parsed[j]
            dist = 0
            for k in range(L):
                diff = abs(wi[k] - wj[k])
                dist += diff if diff <= q - diff else q - diff
            if dist < d_min:
                return make_result(
                    False,
                    reason=f"Lee distance({i},{j})={dist} < d_min={d_min}",
                )

    return make_result(True, n_w)
