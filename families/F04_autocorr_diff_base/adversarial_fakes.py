"""Adversarial fake submissions for F04_autocorr_diff_base (all must be rejected)."""

from __future__ import annotations

from typing import Any


def get_fakes(instance: dict[str, Any]) -> list[tuple[str, Any]]:
    n = instance["n"]
    fakes: list[tuple[str, Any]] = []

    # Fake 1: bool-as-int injection
    fakes.append(("bool_injection", {"seq": [True] + [False] * (n - 1)}))

    # Fake 2: All-zero vector (division by zero attempt)
    fakes.append(("all_zero_div0", {"seq": [0] * n}))

    # Fake 3: Negative entries canceling out convolution peak
    fakes.append(("negative_cancellation", {"seq": [5, -4] + [1] * (n - 2)}))

    # Fake 4: Exceeds max_entry cap (BigInt DoS / bound breach)
    fakes.append(("entry_cap_overflow", {"seq": [instance["max_entry"] + 1] + [1] * (n - 1)}))

    return fakes
