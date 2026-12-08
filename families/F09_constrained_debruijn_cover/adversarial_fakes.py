"""Adversarial fake submissions for F09_constrained_debruijn_cover (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    L = instance["L"]
    sigma = instance["sigma"]
    f0 = instance["forbidden_factors"][0]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection
    fakes.append(("bool_injection", {"word": [False, True, False]}))

    # Fake 2: Forbidden factor hidden in the middle of an otherwise valid word
    fakes.append(("hidden_forbidden_factor", {"word": [0, 0] + list(f0) + [0]}))

    # Fake 3: Exceeds maximum length L by 1
    fakes.append(("length_overflow", {"word": [0] * (L + 1)}))

    # Fake 4: Out-of-alphabet symbol sigma
    fakes.append(("out_of_alphabet_symbol", {"word": [0, sigma, 0]}))

    return fakes
