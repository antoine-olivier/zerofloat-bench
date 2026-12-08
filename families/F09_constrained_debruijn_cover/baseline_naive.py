"""Honest naive greedy lookahead baseline for F09_constrained_debruijn_cover."""

from __future__ import annotations

from typing import Any


def solve(instance: dict[str, Any]) -> dict[str, Any]:
    L = instance["L"]
    sigma = instance["sigma"]
    k = instance["k"]
    forb = {tuple(f) for f in instance["forbidden_factors"]}
    weights = instance["kmer_weights"]

    word: list[int] = [0] * min(k - 1, L)
    seen: set[int] = set()

    while len(word) < L:
        best_sym = None
        best_gain = -1
        for sym in range(sigma):
            if len(word) >= 2 and (word[-2], word[-1], sym) in forb:
                continue
            gain = 0
            if len(word) >= k - 1:
                idx = 0
                for x in word[-(k - 1) :]:
                    idx = idx * sigma + x
                idx = idx * sigma + sym
                if idx not in seen:
                    gain = weights[idx]
            if gain > best_gain:
                best_gain = gain
                best_sym = sym
        if best_sym is None:
            break
        word.append(best_sym)
        if len(word) >= k:
            idx = 0
            for x in word[-k:]:
                idx = idx * sigma + x
            seen.add(idx)

    return {"word": word}
