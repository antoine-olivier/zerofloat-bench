"""Independent verifier (Verifier B) for F03_lee_parity_code.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Precomputed q x q modular Lee lookup table + full parity matrix H @ c.
"""

from __future__ import annotations

from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["codewords"]:
        return _fail("invalid submission schema")
    words = submission["codewords"]
    if type(words) is not list:
        return _fail("codewords must be a list")

    L = instance["L"]
    q = instance["q"]
    m = instance["parity_mod"]
    coeffs = instance["block_coeffs"]
    rhs = instance["block_rhs"]
    d_min = instance["d_min"]
    max_cw = instance["max_codewords"]

    if len(words) > max_cw:
        return _fail("codewords exceeds cap")

    # Build full parity-check matrix H of shape (L//2, L)
    num_blocks = L // 2
    H = [[0] * L for _ in range(num_blocks)]
    for b in range(num_blocks):
        H[b][2 * b] = coeffs[b][0]
        H[b][2 * b + 1] = coeffs[b][1]

    # Precompute Lee distance table via modular differences
    lee_tab = [[min((a - b) % q, (b - a) % q) for b in range(q)] for a in range(q)]

    for i, w in enumerate(words):
        if type(w) is not list or len(w) != L:
            return _fail("invalid codeword length or type")
        for sym in w:
            if type(sym) is not int or sym < 0 or sym >= q:
                return _fail("invalid codeword symbol")
        if i > 0 and w <= words[i - 1]:
            return _fail("codewords not strictly sorted")
        # Matrix-vector check H @ w == rhs (mod m)
        for b in range(num_blocks):
            acc = 0
            row = H[b]
            for j in range(L):
                acc += row[j] * w[j]
            if acc % m != rhs[b]:
                return _fail("parity check failed")

    for i in range(len(words)):
        wi = words[i]
        for j in range(i + 1, len(words)):
            wj = words[j]
            d = sum(lee_tab[wi[k]][wj[k]] for k in range(L))
            if d < d_min:
                return _fail("Lee distance below minimum")

    return {"valid": True, "score": {"num": len(words), "den": 1}, "reason": "ok"}
