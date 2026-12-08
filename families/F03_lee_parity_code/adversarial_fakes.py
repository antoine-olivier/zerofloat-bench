"""Adversarial fake submissions for F03_lee_parity_code (all must be rejected)."""

from __future__ import annotations

from typing import Any


def _find_valid_word(instance: dict[str, Any]) -> list[int]:
    L = instance["L"]
    q = instance["q"]
    m = instance["parity_mod"]
    coeffs = instance["block_coeffs"]
    rhs = instance["block_rhs"]
    w: list[int] = []
    for b in range(L // 2):
        a0, a1 = coeffs[b]
        rb = rhs[b]
        found = None
        for x in range(q):
            for y in range(q):
                if (a0 * x + a1 * y) % m == rb:
                    found = (x, y)
                    break
            if found is not None:
                break
        assert found is not None
        w.extend(found)
    return w


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    w0 = _find_valid_word(instance)
    q = instance["q"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection inside codeword
    w_bool = list(w0)
    w_bool[0] = True if w_bool[0] == 1 else False
    fakes.append(("bool_injection", {"codewords": [w_bool]}))

    # Fake 2: Duplicate valid codeword to inflate code size
    fakes.append(("duplicate_codeword", {"codewords": [w0, list(w0)]}))

    # Fake 3: Two parity-valid codewords whose Lee distance is < d_min (wrap-around trap: 0 vs q-1 has Lee dist 1!)
    # Perturb only first block if possible to keep parity, or modify one symbol by 1 (violating parity)
    w_bad_parity = list(w0)
    w_bad_parity[0] = (w_bad_parity[0] + 1) % q
    fakes.append(("subtle_block_parity_violation", {"codewords": [w_bad_parity]}))

    # Fake 4: Two parity-valid codewords at Lee distance 2 < d_min (add parity_mod to one coordinate if < q)
    m = instance["parity_mod"]
    w_close = list(w0)
    w_close[0] = (w_close[0] + m) % q
    # Check if still parity-valid (Wait: (w0[0]+m)%q might wrap mod q != mod m if q % m != 0, so pick direct +m when w0[0]+m < q else -m)
    if w0[0] + m < q:
        w_close[0] = w0[0] + m
    elif w0[0] - m >= 0:
        w_close[0] = w0[0] - m
    pair = sorted([w0, w_close])
    fakes.append(("lee_distance_violation", {"codewords": pair}))

    return fakes
