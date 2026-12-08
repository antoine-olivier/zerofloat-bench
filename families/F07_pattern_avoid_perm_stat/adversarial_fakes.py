"""Adversarial fake submissions for F07_pattern_avoid_perm_stat (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    n = instance["n"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection (False=0, True=1)
    p_bool = [False, True] + list(range(2, n))
    fakes.append(("bool_injection", {"perm": p_bool}))

    # Fake 2: Not a permutation (repeated high-reward value)
    fakes.append(("duplicate_value_not_perm", {"perm": [0] * n}))

    # Fake 3: Subtle forbidden pattern embedded as a non-contiguous subsequence
    pat = instance["forbidden_patterns"][0]
    # Embed pat as the first 4 elements, followed by 4..n-1
    p_bad = list(pat) + list(range(4, n))
    fakes.append(("forbidden_pattern_embedded", {"perm": p_bad}))

    # Fake 4: Wrong length (n-1)
    fakes.append(("wrong_length", {"perm": list(range(n - 1))}))

    return fakes
