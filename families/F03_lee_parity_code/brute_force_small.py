"""Exact maximum-clique brute-force solver on small sizes (L=4) for F03_lee_parity_code."""

from __future__ import annotations

import itertools
from typing import Any

from families.F03_lee_parity_code.generator import generate
from families.F03_lee_parity_code.verifier_a import verify as verify_a
from families.F03_lee_parity_code.verifier_b import verify as verify_b


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    L = instance["L"]
    q = instance["q"]
    if L > 4 or q > 4:
        raise ValueError("brute_force is intended for L=4, q=4")

    m = instance["parity_mod"]
    coeffs = instance["block_coeffs"]
    rhs = instance["block_rhs"]
    d_min = instance["d_min"]

    # Enumerate all parity-valid words
    valid_words: list[list[int]] = []
    for tup in itertools.product(range(q), repeat=L):
        ok = True
        for b in range(L // 2):
            if (coeffs[b][0] * tup[2 * b] + coeffs[b][1] * tup[2 * b + 1]) % m != rhs[b]:
                ok = False
                break
        if ok:
            valid_words.append(list(tup))

    # Build compatibility bitmask graph
    n = len(valid_words)
    adj = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            d = sum(min((valid_words[i][k] - valid_words[j][k]) % q, (valid_words[j][k] - valid_words[i][k]) % q) for k in range(L))
            if d >= d_min:
                adj[i] |= 1 << j
                adj[j] |= 1 << i

    # Exact branch-and-bound maximum clique
    best: list[int] = []
    nodes_explored = 0

    def dfs(clique: list[int], cand_mask: int) -> None:
        nonlocal best, nodes_explored
        nodes_explored += 1
        if len(clique) + cand_mask.bit_count() <= len(best):
            return
        if cand_mask == 0:
            if len(clique) > len(best):
                best = list(clique)
            return
        while cand_mask:
            if len(clique) + cand_mask.bit_count() <= len(best):
                return
            lsb = cand_mask & -cand_mask
            v = lsb.bit_length() - 1
            cand_mask ^= lsb
            dfs(clique + [v], cand_mask & adj[v])

    dfs([], (1 << n) - 1)
    best_words = sorted(valid_words[i] for i in best)
    sub = {"codewords": best_words}
    ra = verify_a(instance, sub)
    rb = verify_b(instance, sub)
    assert ra["valid"] and rb["valid"] and ra["score"] == rb["score"], f"Mismatch: {ra} vs {rb}"

    return {
        "L": L,
        "q": q,
        "parity_valid_words": n,
        "nodes_explored": nodes_explored,
        "best_score": ra["score"],
        "best_submission": sub,
    }


if __name__ == "__main__":
    inst = generate(seed=303, size=4)
    print(brute_force(inst))
