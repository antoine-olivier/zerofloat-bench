"""Exact rational LP vertex-enumeration brute-force solver on small graphs (n=5) for F10_frac_chromatic_dual_cert."""

from __future__ import annotations

import itertools
from fractions import Fraction
from typing import Any

from families.F10_frac_chromatic_dual_cert.generator import generate
from families.F10_frac_chromatic_dual_cert.verifier_a import verify as verify_a
from families.F10_frac_chromatic_dual_cert.verifier_b import verify as verify_b


def _solve_exact_linear_system(mat: list[list[Fraction]], rhs: list[Fraction]) -> list[Fraction] | None:
    """Solve square k x k rational linear system M x = b exactly, or return None if singular."""
    k = len(mat)
    a = [row[:] + [rhs[i]] for i, row in enumerate(mat)]
    for col in range(k):
        piv = -1
        for r in range(col, k):
            if a[r][col] != 0:
                piv = r
                break
        if piv == -1:
            return None
        a[col], a[piv] = a[piv], a[col]
        pv = a[col][col]
        for j in range(col, k + 1):
            a[col][j] /= pv
        for r in range(k):
            if r != col and a[r][col] != 0:
                f = a[r][col]
                for j in range(col, k + 1):
                    a[r][j] -= f * a[col][j]
    return [a[i][k] for i in range(k)]


def brute_force(instance: dict[str, Any]) -> dict[str, Any]:
    """Exact optimal weighted fractional chromatic number via BFS vertex enumeration on n <= 6."""
    n = instance["n"]
    if n > 6:
        raise ValueError("brute_force is intended for n <= 6")

    adj: list[set[int]] = [set() for _ in range(n)]
    for u, v in instance["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    w = instance["vertex_weights"]

    # Enumerate all maximal independent sets
    all_isets: list[tuple[int, ...]] = []
    for mask in range(1, 1 << n):
        verts = [i for i in range(n) if (mask >> i) & 1]
        if all(verts[j] not in adj[verts[i]] for i in range(len(verts)) for j in range(i + 1, len(verts))):
            all_isets.append(tuple(verts))
    # Keep maximal independent sets only (optimal LP solution always supported on maximal IS)
    max_isets = [
        s for s in all_isets
        if not any(set(s) < set(t) for t in all_isets)
    ]
    m = len(max_isets)

    # LP: min sum_{j=0}^{m-1} x_j  s.t.  sum_{j: v in I_j} x_j >= w[v], x_j >= 0.
    # Every vertex of the feasible polyhedron has k active variables (1 <= k <= min(n, m))
    # and k tight vertex constraints!
    best_score: Fraction | None = None
    best_sub: dict[str, Any] = {"classes": []}
    checked_bases = 0

    for k in range(1, min(n, m) + 1):
        for col_idx in itertools.combinations(range(m), k):
            for row_idx in itertools.combinations(range(n), k):
                checked_bases += 1
                M = [
                    [Fraction(1 if row_idx[r] in max_isets[col_idx[c]] else 0) for c in range(k)]
                    for r in range(k)
                ]
                b = [Fraction(w[row_idx[r]]) for r in range(k)]
                sol = _solve_exact_linear_system(M, b)
                if sol is None:
                    continue
                if any(x <= 0 for x in sol):
                    continue
                # Build submission and check with BOTH verifier_a and verifier_b
                classes = [
                    {
                        "set": list(max_isets[col_idx[c]]),
                        "weight": [sol[c].numerator, sol[c].denominator],
                    }
                    for c in range(k)
                ]
                sub = {"classes": classes}
                ra = verify_a(instance, sub)
                rb = verify_b(instance, sub)
                assert ra["valid"] == rb["valid"] and ra["score"] == rb["score"], (
                    f"Divergence on {sub}: A={ra} B={rb}"
                )
                if ra["valid"]:
                    sc = Fraction(ra["score"]["num"], ra["score"]["den"])
                    if best_score is None or sc < best_score:
                        best_score = sc
                        best_sub = sub

    assert best_score is not None
    return {
        "n": n,
        "maximal_independent_sets": m,
        "checked_bases": checked_bases,
        "best_score": {"num": best_score.numerator, "den": best_score.denominator},
        "best_submission": best_sub,
    }


if __name__ == "__main__":
    inst = generate(seed=1010, size=5)
    print(brute_force(inst))
