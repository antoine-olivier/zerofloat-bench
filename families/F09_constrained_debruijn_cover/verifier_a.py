"""Primary verifier (Verifier A) for F09_constrained_debruijn_cover.

100% Python stdlib, exact int arithmetic, zero floats, fail-closed.
Algorithm: Rolling integer base-sigma window + tuple-set forbidden check.
"""

from __future__ import annotations

from typing import Any

from common.score import is_strict_int, make_result


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"word"}:
        return make_result(False, reason="submission must have exact key {'word'}")

    word = submission["word"]
    if type(word) is not list:
        return make_result(False, reason="'word' must be a list")

    L = instance["L"]
    sigma = instance["sigma"]
    k = instance["k"]
    kmer_weights = instance["kmer_weights"]

    if len(word) > L:
        return make_result(False, reason=f"word length {len(word)} exceeds L={L}")

    for idx, ch in enumerate(word):
        if not is_strict_int(ch):
            return make_result(False, reason=f"word[{idx}] must be strict int")
        if ch < 0 or ch >= sigma:
            return make_result(False, reason=f"word[{idx}]={ch} out of alphabet [0,{sigma - 1}]")

    forb_set = {tuple(f) for f in instance["forbidden_factors"]}
    m = len(word)
    for i in range(m - 2):
        if (word[i], word[i + 1], word[i + 2]) in forb_set:
            return make_result(False, reason=f"forbidden factor at index {i}")

    if m < k:
        return make_result(True, 0)

    seen_kmers: set[int] = set()
    mod_pow = sigma ** (k - 1)
    val = 0
    for i in range(k):
        val = val * sigma + word[i]
    seen_kmers.add(val)

    for i in range(k, m):
        val = (val % mod_pow) * sigma + word[i]
        seen_kmers.add(val)

    total = sum(kmer_weights[idx] for idx in seen_kmers)
    return make_result(True, total)
