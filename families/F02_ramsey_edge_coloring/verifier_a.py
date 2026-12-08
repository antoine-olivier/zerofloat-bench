"""Primary verifier (Verifier A) for F02_ramsey_edge_coloring.

100% Python stdlib, exact int arithmetic, zero floats, fail-closed.
Algorithm: Bitmask adjacency representation for K3, C4, and K4 detection.
"""

from __future__ import annotations

from typing import Any

from common.score import is_strict_int, make_result


def _has_forbidden_bitmask(adj: list[int], n: int, h: str) -> bool:
    if h == "K3":
        for u in range(n):
            au = adj[u]
            for v in range(u + 1, n):
                if (au >> v) & 1:
                    if au & adj[v]:
                        return True
        return False
    if h == "C4":
        for u in range(n):
            au = adj[u]
            for v in range(u + 1, n):
                if (au & adj[v]).bit_count() >= 2:
                    return True
        return False
    if h == "K4":
        for u in range(n):
            au = adj[u]
            for v in range(u + 1, n):
                if not ((au >> v) & 1):
                    continue
                common = au & adj[v]
                if common.bit_count() < 2:
                    continue
                # Check if any two vertices in common are adjacent
                c_tmp = common
                while c_tmp:
                    lsb = c_tmp & -c_tmp
                    w = lsb.bit_length() - 1
                    c_tmp ^= lsb
                    if common & adj[w]:
                        return True
        return False
    raise ValueError(f"Unknown forbidden subgraph {h}")


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict:
        return make_result(False, reason="submission must be a dict")
    if set(submission.keys()) != {"edges"}:
        return make_result(False, reason="submission must have exact key {'edges'}")

    edges = submission["edges"]
    if type(edges) is not list:
        return make_result(False, reason="'edges' must be a list")

    n = instance["n"]
    weights = instance["weights"]
    max_edges = n * (n - 1) // 2
    if len(edges) > max_edges:
        return make_result(False, reason="too many edges")

    adj1 = [0] * n
    adj2 = [0] * n
    prev_pair: tuple[int, int] | None = None
    total = 0

    for item in edges:
        if type(item) is not list or len(item) != 3:
            return make_result(False, reason="each edge must be a 3-element list [u, v, c]")
        u, v, c = item
        if not (is_strict_int(u) and is_strict_int(v) and is_strict_int(c)):
            return make_result(False, reason="u, v, c must be strict ints")
        if not (0 <= u < v < n):
            return make_result(False, reason=f"invalid vertex pair ({u}, {v})")
        if c not in (1, 2):
            return make_result(False, reason=f"invalid color {c}, must be 1 or 2")
        pair = (u, v)
        if prev_pair is not None and pair <= prev_pair:
            return make_result(False, reason="edges must be strictly sorted by (u, v) without duplicates")
        prev_pair = pair

        if c == 1:
            adj1[u] |= 1 << v
            adj1[v] |= 1 << u
        else:
            adj2[u] |= 1 << v
            adj2[v] |= 1 << u
        total += weights[u][v]

    if _has_forbidden_bitmask(adj1, n, instance["forbid_color1"]):
        return make_result(False, reason=f"color 1 contains forbidden {instance['forbid_color1']}")
    if _has_forbidden_bitmask(adj2, n, instance["forbid_color2"]):
        return make_result(False, reason=f"color 2 contains forbidden {instance['forbid_color2']}")

    return make_result(True, total)
