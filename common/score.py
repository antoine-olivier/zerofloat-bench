"""Canonical exact score & strict type helpers (100% Python stdlib, zero float)."""

from __future__ import annotations

from fractions import Fraction
from typing import Any


def is_strict_int(x: Any) -> bool:
    """Return True iff x is an exact Python int and NOT a bool."""
    return type(x) is int


def format_exact_score(val: int | Fraction) -> dict[str, int]:
    """Serialize an exact int or Fraction into canonical reduced {num, den}."""
    if type(val) is int:
        return {"num": val, "den": 1}
    if isinstance(val, Fraction):
        return {"num": int(val.numerator), "den": int(val.denominator)}
    raise TypeError(f"Score must be strict int or Fraction, got {type(val).__name__}")


def parse_exact_score(obj: dict[str, int]) -> Fraction:
    """Parse canonical {num, den} back into Fraction."""
    if type(obj) is not dict or set(obj.keys()) != {"num", "den"}:
        raise ValueError("Invalid serialized score")
    num, den = obj["num"], obj["den"]
    if type(num) is not int or type(den) is not int or den <= 0:
        raise ValueError("Invalid score numerator/denominator")
    return Fraction(num, den)


def make_result(valid: bool, score: int | Fraction | None = None, reason: str = "ok") -> dict[str, Any]:
    """Canonical verifier output dictionary."""
    if not valid:
        return {"valid": False, "score": None, "reason": str(reason)}
    if score is None:
        raise ValueError("Valid result must carry an exact score")
    return {"valid": True, "score": format_exact_score(score), "reason": "ok"}
