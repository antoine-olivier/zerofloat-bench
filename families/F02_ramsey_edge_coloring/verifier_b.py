"""Independent verifier (Verifier B) for F02_ramsey_edge_coloring.

100% Python stdlib, zero shared validation with verifier_a, zero floats.
Algorithm: Explicit adjacency matrix + A^2 matrix product for C4 + direct triple/quad scan.
"""

from __future__ import annotations

from typing import Any


def _fail(msg: str) -> dict[str, Any]:
    return {"valid": False, "score": None, "reason": msg}


def _has_forbidden_matrix(mat: list[list[int]], n: int, h: str) -> bool:
    if h == "K3":
        for i in range(n):
            for j in range(i + 1, n):
                if mat[i][j]:
                    for k in range(j + 1, n):
                        if mat[i][k] and mat[j][k]:
                            return True
        return False
    if h == "C4":
        # Compute off-diagonal entries of mat^2: number of common neighbors
        for i in range(n):
            row_i = mat[i]
            for j in range(i + 1, n):
                row_j = mat[j]
                cnt = 0
                for k in range(n):
                    if row_i[k] and row_j[k]:
                        cnt += 1
                        if cnt >= 2:
                            return True
        return False
    if h == "K4":
        for i in range(n):
            for j in range(i + 1, n):
                if not mat[i][j]:
                    continue
                for k in range(j + 1, n):
                    if not (mat[i][k] and mat[j][k]):
                        continue
                    for l in range(k + 1, n):
                        if mat[i][l] and mat[j][l] and mat[k][l]:
                            return True
        return False
    raise ValueError(f"Unknown subgraph {h}")


def verify(instance: dict[str, Any], submission: Any) -> dict[str, Any]:
    if type(submission) is not dict or list(submission.keys()) != ["edges"]:
        return _fail("invalid submission schema")
    edges = submission["edges"]
    if type(edges) is not list:
        return _fail("edges must be list")

    n = instance["n"]
    weights = instance["weights"]
    if len(edges) > n * (n - 1) // 2:
        return _fail("too many edges")

    m1 = [[0] * n for _ in range(n)]
    m2 = [[0] * n for _ in range(n)]
    seen_pairs: set[tuple[int, int]] = set()
    prev: tuple[int, int] | None = None
    score = 0

    for e in edges:
        if type(e) is not list or len(e) != 3:
            return _fail("malformed edge")
        u, v, c = e[0], e[1], e[2]
        if type(u) is not int or type(v) is not int or type(c) is not int:
            return _fail("non-int edge entry")
        if u < 0 or v <= u or v >= n:
            return _fail("edge vertices out of range or unordered")
        if c != 1 and c != 2:
            return _fail("color must be 1 or 2")
        if (u, v) in seen_pairs:
            return _fail("duplicate edge")
        if prev is not None and (u, v) <= prev:
            return _fail("edges not strictly sorted")
        seen_pairs.add((u, v))
        prev = (u, v)
        if c == 1:
            m1[u][v] = 1
            m1[v][u] = 1
        else:
            m2[u][v] = 1
            m2[v][u] = 1
        score += weights[u][v]

    if _has_forbidden_matrix(m1, n, instance["forbid_color1"]):
        return _fail("forbidden subgraph in color 1")
    if _has_forbidden_matrix(m2, n, instance["forbid_color2"]):
        return _fail("forbidden subgraph in color 2")

    return {"valid": True, "score": {"num": score, "den": 1}, "reason": "ok"}
