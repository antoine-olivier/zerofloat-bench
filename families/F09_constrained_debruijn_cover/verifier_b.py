"""Independent verifier (Verifier B) for F09_constrained_debruijn_cover.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: String-based substring search for forbidden factors + explicit slice deduplication.
"""

from __future__ import annotations

from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["word"]:
        return _fail("invalid submission schema")
    word = submission["word"]
    if type(word) is not list:
        return _fail("word must be a list")

    L = instance["L"]
    sigma = instance["sigma"]
    k = instance["k"]
    kmer_weights = instance["kmer_weights"]

    if len(word) > L:
        return _fail("word exceeds maximum length")

    chars: list[str] = []
    for ch in word:
        if type(ch) is not int or ch < 0 or ch >= sigma:
            return _fail("invalid symbol in word")
        chars.append(str(ch))

    w_str = "".join(chars)
    for f in instance["forbidden_factors"]:
        f_str = "".join(str(x) for x in f)
        if f_str in w_str:
            return _fail(f"forbidden factor {f} found")

    if len(word) < k:
        return {"valid": True, "score": {"num": 0, "den": 1}, "reason": "ok"}

    slices = sorted({tuple(word[i : i + k]) for i in range(len(word) - k + 1)})
    score = 0
    for tup in slices:
        idx = 0
        for d in tup:
            idx = idx * sigma + d
        score += kmer_weights[idx]

    return {"valid": True, "score": {"num": score, "den": 1}, "reason": "ok"}
