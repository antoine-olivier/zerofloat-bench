"""Deterministic, cross-version SHA-256 counter-mode PRNG (100% Python stdlib).

Using hashlib.sha256 instead of random.Random guarantees identical instance
generation across all Python versions and platforms.
"""

from __future__ import annotations

import hashlib
from typing import Sequence, TypeVar

T = TypeVar("T")


class DetRNG:
    """Deterministic PRNG backed by SHA-256(domain || seed || counter)."""

    def __init__(self, domain: str, seed: int) -> None:
        if type(domain) is not str or not domain:
            raise ValueError("domain must be a non-empty str")
        if type(seed) is not int:
            raise TypeError("seed must be a strict int (not bool)")
        self._prefix = f"OpenConstruct-10|{domain}|{seed}|".encode("utf-8")
        self._counter = 0

    def next_u64(self) -> int:
        digest = hashlib.sha256(self._prefix + str(self._counter).encode("ascii")).digest()
        self._counter += 1
        return int.from_bytes(digest[:8], "big", signed=False)

    def randrange(self, stop: int) -> int:
        if type(stop) is not int or stop <= 0:
            raise ValueError("stop must be a positive int")
        # Rejection sampling to avoid modulo bias
        limit = (1 << 64) - ((1 << 64) % stop)
        while True:
            v = self.next_u64()
            if v < limit:
                return v % stop

    def randint(self, a: int, b: int) -> int:
        if type(a) is not int or type(b) is not int or a > b:
            raise ValueError("invalid randint bounds")
        return a + self.randrange(b - a + 1)

    def choice(self, seq: Sequence[T]) -> T:
        if not seq:
            raise ValueError("cannot choose from empty sequence")
        return seq[self.randrange(len(seq))]

    def shuffle(self, items: list[T]) -> None:
        for i in range(len(items) - 1, 0, -1):
            j = self.randrange(i + 1)
            items[i], items[j] = items[j], items[i]

    def sample(self, seq: Sequence[T], k: int) -> list[T]:
        if type(k) is not int or k < 0 or k > len(seq):
            raise ValueError("invalid sample size")
        pool = list(seq)
        out: list[T] = []
        for i in range(k):
            j = i + self.randrange(len(pool) - i)
            pool[i], pool[j] = pool[j], pool[i]
            out.append(pool[i])
        return out
