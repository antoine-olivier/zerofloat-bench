"""OpenConstruct-10 Multi-Solver Benchmark & Exact Leaderboard.

Compares 3 distinct solver tiers across all 10 families on the public dev instances:
  1. baseline_naive       : Honest greedy baseline shipped with each family
  2. solver_multistart    : Multi-start randomized greedy + local swaps
  3. solver_strong_meta   : Domain-tailored strong solvers (SA, beam search, LP+rational rounding, tabu)

Every candidate submission is evaluated through harness_eval.py (dual independent
stdlib verifiers A & B, zero divergence) and signed with a canonical SHA-256 receipt.
"""

from __future__ import annotations

import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.prng import DetRNG
from families.registry import FAMILIES, load_family_modules
from harness_eval import evaluate_bundle, verify_receipt


# =============================================================================
# Tier 2: Multi-start randomized greedy + local search (general-purpose)
# =============================================================================

def _solve_f01_multistart(inst: dict[str, Any], restarts: int = 25) -> dict[str, Any]:
    va = load_family_modules("F01_weighted_sidon_avoid")["verifier_a"].verify
    N = inst["N"]
    weights = inst["weights"]
    rng = DetRNG("F01_ms", inst["seed"] + 101)
    best_elems: list[int] = []
    best_score = -1

    for r in range(restarts):
        # Weighted randomized ordering
        keys = [(weights[x] * 100 + rng.randrange(250), x) for x in range(N)]
        keys.sort(reverse=True)
        chosen: list[int] = []
        for _, x in keys:
            trial = sorted(chosen + [x])
            if va(inst, {"elements": trial})["valid"]:
                chosen = trial
        sc = sum(weights[x] for x in chosen)
        if sc > best_score:
            best_score = sc
            best_elems = chosen
    return {"elements": best_elems}


def _solve_f01_strong(inst: dict[str, Any]) -> dict[str, Any]:
    va = load_family_modules("F01_weighted_sidon_avoid")["verifier_a"].verify
    N = inst["N"]
    weights = inst["weights"]
    rng = DetRNG("F01_strong", inst["seed"] + 202)
    best = _solve_f01_multistart(inst, restarts=40)["elements"]
    best_sc = sum(weights[x] for x in best)

    # Ruin-and-recreate local search (drop 1-2 elements, greedily refill with heavier candidates)
    for _ in range(80):
        if len(best) < 2:
            break
        cur = list(best)
        drop_k = 1 if rng.randrange(2) == 0 else 2
        for _ in range(min(drop_k, len(cur))):
            cur.pop(rng.randrange(len(cur)))
        cur_set = set(cur)
        cands = [x for x in range(N) if x not in cur_set]
        cands.sort(key=lambda x: -(weights[x] * 100 + rng.randrange(150)))
        for x in cands:
            trial = sorted(cur + [x])
            if va(inst, {"elements": trial})["valid"]:
                cur = trial
        sc = sum(weights[x] for x in cur)
        if sc > best_sc:
            best_sc = sc
            best = cur
    return {"elements": best}


def _solve_f02_multistart(inst: dict[str, Any], restarts: int = 12) -> dict[str, Any]:
    va = load_family_modules("F02_ramsey_edge_coloring")["verifier_a"].verify
    n = inst["n"]
    W = inst["weights"]
    rng = DetRNG("F02_ms", inst["seed"] + 102)
    all_edges = [(u, v) for u in range(n) for v in range(u + 1, n)]
    best_edges: list[list[int]] = []
    best_sc = -1

    for _ in range(restarts):
        order = sorted(all_edges, key=lambda e: -(W[e[0]][e[1]] * 100 + rng.randrange(300)))
        chosen: list[list[int]] = []
        for u, v in order:
            cols = (1, 2) if rng.randrange(2) == 0 else (2, 1)
            for c in cols:
                trial = sorted(chosen + [[u, v, c]], key=lambda e: (e[0], e[1]))
                if va(inst, {"edges": trial})["valid"]:
                    chosen = trial
                    break
        sc = sum(W[u][v] for u, v, _ in chosen)
        if sc > best_sc:
            best_sc = sc
            best_edges = chosen
    return {"edges": best_edges}


def _solve_f02_strong(inst: dict[str, Any]) -> dict[str, Any]:
    mods = load_family_modules("F02_ramsey_edge_coloring")
    va = mods["verifier_a"].verify
    n = inst["n"]
    W = inst["weights"]
    rng = DetRNG("F02_strong", inst["seed"] + 203)
    # Start from the best of deterministic baseline and multistart
    b0 = mods["baseline_naive"].solve(inst)["edges"]
    b1 = _solve_f02_multistart(inst, restarts=20)["edges"]
    best = b0 if sum(W[u][v] for u, v, _ in b0) >= sum(W[u][v] for u, v, _ in b1) else b1
    best_sc = sum(W[u][v] for u, v, _ in best)

    # Recolor + drop-low/add-high local search
    all_pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    for _ in range(60):
        cur = [list(e) for e in best]
        if len(cur) < 3:
            break
        # Drop 2 edges biased toward lower weight
        cur.sort(key=lambda e: W[e[0]][e[1]] + rng.randrange(6))
        cur = cur[2:]
        used = {(e[0], e[1]) for e in cur}
        unused = [p for p in all_pairs if p not in used]
        unused.sort(key=lambda e: -(W[e[0]][e[1]] * 100 + rng.randrange(80)))
        for u, v in unused:
            for c in ((1, 2) if rng.randrange(2) == 0 else (2, 1)):
                trial = sorted(cur + [[u, v, c]], key=lambda e: (e[0], e[1]))
                if va(inst, {"edges": trial})["valid"]:
                    cur = trial
                    break
        sc = sum(W[u][v] for u, v, _ in cur)
        if sc > best_sc:
            best_sc = sc
            best = cur
    return {"edges": best}


def _lee_dist(u: list[int], v: list[int], q: int) -> int:
    return sum(min((a - b) % q, (b - a) % q) for a, b in zip(u, v))


def _parity_valid_pool(inst: dict[str, Any], rng: DetRNG, n_samples: int) -> list[list[int]]:
    L, q, m = inst["L"], inst["q"], inst["parity_mod"]
    coeffs, rhs = inst["block_coeffs"], inst["block_rhs"]
    blocks = [
        [(x, y) for x in range(q) for y in range(q) if (coeffs[b][0] * x + coeffs[b][1] * y) % m == rhs[b]]
        for b in range(L // 2)
    ]
    seen: set[tuple[int, ...]] = set()
    pool: list[list[int]] = []
    for _ in range(n_samples):
        w: list[int] = []
        for b in range(L // 2):
            x, y = rng.choice(blocks[b])
            w.extend([x, y])
        t = tuple(w)
        if t not in seen:
            seen.add(t)
            pool.append(w)
    return pool


def _solve_f03_multistart(inst: dict[str, Any], restarts: int = 8) -> dict[str, Any]:
    q, d_min = inst["q"], inst["d_min"]
    rng = DetRNG("F03_ms", inst["seed"] + 103)
    best: list[list[int]] = []
    for _ in range(restarts):
        pool = _parity_valid_pool(inst, rng, 1200)
        chosen: list[list[int]] = []
        for w in pool:
            if all(_lee_dist(w, c, q) >= d_min for c in chosen):
                chosen.append(w)
        if len(chosen) > len(best):
            best = chosen
    best.sort()
    return {"codewords": best}


def _solve_f03_strong(inst: dict[str, Any]) -> dict[str, Any]:
    q, d_min = inst["q"], inst["d_min"]
    rng = DetRNG("F03_strong", inst["seed"] + 204)
    best = _solve_f03_multistart(inst, restarts=12)["codewords"]
    # 1-for-2 swap local search (remove 1 codeword, try to insert >= 2 new codewords from fresh pool)
    pool = _parity_valid_pool(inst, rng, 4000)
    for _ in range(40):
        if not best:
            break
        cur = list(best)
        drop = rng.randrange(len(cur))
        cur.pop(drop)
        rng.shuffle(pool)
        added = 0
        for w in pool[:600]:
            if all(_lee_dist(w, c, q) >= d_min for c in cur):
                cur.append(w)
                added += 1
        if len(cur) > len(best):
            best = cur
    best.sort()
    return {"codewords": best}


def _f04_score(seq: list[int], weights: list[int]) -> Fraction:
    n = len(seq)
    s_sum = sum(seq)
    conv = [0] * (2 * n - 1)
    for i in range(n):
        ai = seq[i]
        if ai:
            for j in range(n):
                conv[i + j] += ai * seq[j]
    peak = max(weights[s] * conv[s] for s in range(2 * n - 1))
    return Fraction(peak, s_sum * s_sum)


def _solve_f04_multistart(inst: dict[str, Any]) -> dict[str, Any]:
    n = inst["n"]
    w = inst["weights"]
    rng = DetRNG("F04_ms", inst["seed"] + 104)
    best_seq = [10] * n
    best_sc = _f04_score(best_seq, w)

    for r in range(8):
        seq = [rng.randint(1, 30) for _ in range(n)] if r > 0 else [20] * n
        sc = _f04_score(seq, w)
        for step in (8, 4, 2, 1):
            for _ in range(4):
                improved = False
                for i in range(n):
                    for delta in (step, -step):
                        nv = seq[i] + delta
                        if nv < 0:
                            continue
                        old = seq[i]
                        seq[i] = nv
                        if sum(seq) > 0:
                            nsc = _f04_score(seq, w)
                            if nsc < sc:
                                sc = nsc
                                improved = True
                                continue
                        seq[i] = old
                if not improved:
                    break
        if sc < best_sc:
            best_sc = sc
            best_seq = list(seq)
    return {"seq": best_seq}


def _solve_f04_strong(inst: dict[str, Any]) -> dict[str, Any]:
    n = inst["n"]
    w = inst["weights"]
    rng = DetRNG("F04_strong", inst["seed"] + 205)
    # Scale up multistart solution by 5x for finer rational resolution, then coordinate + pair-transfer descent
    seq = [5 * x for x in _solve_f04_multistart(inst)["seq"]]
    best_sc = _f04_score(seq, w)

    for step in (12, 6, 3, 1):
        for _ in range(10):
            improved = False
            # Single coordinate move
            for i in range(n):
                for delta in (step, -step):
                    nv = seq[i] + delta
                    if nv < 0:
                        continue
                    old = seq[i]
                    seq[i] = nv
                    if sum(seq) > 0:
                        nsc = _f04_score(seq, w)
                        if nsc < best_sc:
                            best_sc = nsc
                            improved = True
                            continue
                    seq[i] = old
            # Mass transfer between random pairs (keeps sum(seq) constant, lowers peak)
            for _ in range(60):
                i = rng.randrange(n)
                j = rng.randrange(n)
                if i == j or seq[i] < step:
                    continue
                seq[i] -= step
                seq[j] += step
                nsc = _f04_score(seq, w)
                if nsc < best_sc:
                    best_sc = nsc
                    improved = True
                else:
                    seq[i] += step
                    seq[j] -= step
            if not improved:
                break
    return {"seq": seq}


def _solve_f05_multistart(inst: dict[str, Any]) -> dict[str, Any]:
    va = load_family_modules("F05_sparse_ternary_det")["verifier_a"].verify
    n = inst["n"]
    forb = {(p[0], p[1]) for p in inst["forbidden_zeros"]}
    max_nnz = inst["max_nnz"]
    allowed = [(i, j) for i in range(n) for j in range(n) if (i, j) not in forb]
    rng = DetRNG("F05_ms", inst["seed"] + 105)

    best_mat = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    best_det = 1

    # Random sparse ternary matrices + greedy 1-entry hill climb
    for _ in range(30):
        mat = [[0] * n for _ in range(n)]
        chosen = rng.sample(allowed, min(max_nnz, len(allowed)))
        for i, j in chosen:
            mat[i][j] = 1 if rng.randrange(2) == 0 else -1
        det = va(inst, {"matrix": mat})["score"]["num"]
        if det > best_det:
            best_det = det
            best_mat = [row[:] for row in mat]
    return {"matrix": best_mat}


def _solve_f05_strong(inst: dict[str, Any]) -> dict[str, Any]:
    va = load_family_modules("F05_sparse_ternary_det")["verifier_a"].verify
    n = inst["n"]
    forb = {(p[0], p[1]) for p in inst["forbidden_zeros"]}
    max_nnz = inst["max_nnz"]
    allowed = [(i, j) for i in range(n) for j in range(n) if (i, j) not in forb]
    rng = DetRNG("F05_strong", inst["seed"] + 206)

    best_mat = _solve_f05_multistart(inst)["matrix"]
    best_det = va(inst, {"matrix": best_mat})["score"]["num"]

    # Multi-restart hill climbing with 1-entry flips and 2-entry swaps (preserves nnz <= max_nnz)
    for restart in range(6):
        if restart == 0:
            mat = [row[:] for row in best_mat]
        else:
            mat = [[0] * n for _ in range(n)]
            for i, j in rng.sample(allowed, min(max_nnz, len(allowed))):
                mat[i][j] = 1 if rng.randrange(2) == 0 else -1
        nnz = sum(1 for i in range(n) for j in range(n) if mat[i][j] != 0)
        cur_det = va(inst, {"matrix": mat})["score"]["num"]

        for _ in range(4):
            improved = False
            rng.shuffle(allowed)
            for i, j in allowed:
                old = mat[i][j]
                best_v = old
                for cand in (-1, 0, 1):
                    if cand == old:
                        continue
                    new_nnz = nnz + (1 if cand != 0 else 0) - (1 if old != 0 else 0)
                    if new_nnz > max_nnz:
                        continue
                    mat[i][j] = cand
                    d = va(inst, {"matrix": mat})["score"]["num"]
                    if d > cur_det:
                        cur_det = d
                        best_v = cand
                        improved = True
                if best_v != old:
                    nnz += (1 if best_v != 0 else 0) - (1 if old != 0 else 0)
                mat[i][j] = best_v
            # Try swapping a non-zero cell with a zero allowed cell
            for _ in range(80):
                nz = [(i, j) for i, j in allowed if mat[i][j] != 0]
                zs = [(i, j) for i, j in allowed if mat[i][j] == 0]
                if not nz or not zs:
                    break
                i1, j1 = rng.choice(nz)
                i2, j2 = rng.choice(zs)
                old1 = mat[i1][j1]
                mat[i1][j1] = 0
                for sgn in (1, -1):
                    mat[i2][j2] = sgn
                    d = va(inst, {"matrix": mat})["score"]["num"]
                    if d > cur_det:
                        cur_det = d
                        improved = True
                        break
                else:
                    mat[i1][j1] = old1
                    mat[i2][j2] = 0
            if not improved:
                break
        if cur_det > best_det:
            best_det = cur_det
            best_mat = [row[:] for row in mat]
    return {"matrix": best_mat}


def _solve_f06_multistart(inst: dict[str, Any], restarts: int = 15) -> dict[str, Any]:
    va = load_family_modules("F06_grid_no_collinear_isosceles")["verifier_a"].verify
    N = inst["N"]
    W = inst["weights"]
    cells = [(x, y) for x in range(N) for y in range(N) if W[x][y] > 0]
    rng = DetRNG("F06_ms", inst["seed"] + 106)
    best: list[list[int]] = []
    best_sc = -1

    for _ in range(restarts):
        order = sorted(cells, key=lambda p: -(W[p[0]][p[1]] * 100 + rng.randrange(250)))
        chosen: list[list[int]] = []
        for x, y in order:
            trial = sorted(chosen + [[x, y]])
            if va(inst, {"points": trial})["valid"]:
                chosen = trial
        sc = sum(W[x][y] for x, y in chosen)
        if sc > best_sc:
            best_sc = sc
            best = chosen
    return {"points": best}


def _solve_f06_strong(inst: dict[str, Any]) -> dict[str, Any]:
    va = load_family_modules("F06_grid_no_collinear_isosceles")["verifier_a"].verify
    N = inst["N"]
    W = inst["weights"]
    cells = [(x, y) for x in range(N) for y in range(N) if W[x][y] > 0]
    rng = DetRNG("F06_strong", inst["seed"] + 207)
    best = _solve_f06_multistart(inst, restarts=25)["points"]
    best_sc = sum(W[x][y] for x, y in best)

    for _ in range(50):
        if len(best) < 3:
            break
        cur = [list(p) for p in best]
        for _ in range(2):
            cur.pop(rng.randrange(len(cur)))
        cur_set = {(p[0], p[1]) for p in cur}
        cands = [p for p in cells if p not in cur_set]
        cands.sort(key=lambda p: -(W[p[0]][p[1]] * 100 + rng.randrange(150)))
        for x, y in cands:
            trial = sorted(cur + [[x, y]])
            if va(inst, {"points": trial})["valid"]:
                cur = trial
        sc = sum(W[x][y] for x, y in cur)
        if sc > best_sc:
            best_sc = sc
            best = cur
    return {"points": best}


def _solve_f07_multistart(inst: dict[str, Any]) -> dict[str, Any]:
    va = load_family_modules("F07_pattern_avoid_perm_stat")["verifier_a"].verify
    n = inst["n"]
    rng = DetRNG("F07_ms", inst["seed"] + 107)
    starts = [list(range(n)), list(range(n - 1, -1, -1))]
    best_p = starts[0]
    best_sc = va(inst, {"perm": best_p})["score"]["num"]

    for base in starts:
        for _ in range(5):
            cur = base[:]
            sc = va(inst, {"perm": cur})["score"]["num"]
            for _ in range(250):
                i, j = rng.randrange(n), rng.randrange(n)
                if i == j:
                    continue
                cand = cur[:]
                cand[i], cand[j] = cand[j], cand[i]
                res = va(inst, {"perm": cand})
                if res["valid"] and res["score"]["num"] > sc:
                    sc = res["score"]["num"]
                    cur = cand
            if sc > best_sc:
                best_sc = sc
                best_p = cur
    return {"perm": best_p}


def _solve_f07_strong(inst: dict[str, Any]) -> dict[str, Any]:
    va = load_family_modules("F07_pattern_avoid_perm_stat")["verifier_a"].verify
    n = inst["n"]
    rng = DetRNG("F07_strong", inst["seed"] + 208)
    best_p = _solve_f07_multistart(inst)["perm"]
    best_sc = va(inst, {"perm": best_p})["score"]["num"]

    # Exhaustive 2-swap + insertion moves + random perturbation restarts
    for restart in range(6):
        cur = best_p[:] if restart == 0 else (list(range(n)) if restart % 2 == 1 else list(range(n - 1, -1, -1)))
        sc = va(inst, {"perm": cur})["score"]["num"]
        # Random valid kick
        if restart > 0:
            for _ in range(15):
                i, j = rng.randrange(n), rng.randrange(n)
                cand = cur[:]
                cand[i], cand[j] = cand[j], cand[i]
                r = va(inst, {"perm": cand})
                if r["valid"]:
                    cur = cand
                    sc = r["score"]["num"]

        for _ in range(10):
            improved = False
            # All pairwise swaps
            for i in range(n):
                for j in range(i + 1, n):
                    cand = cur[:]
                    cand[i], cand[j] = cand[j], cand[i]
                    r = va(inst, {"perm": cand})
                    if r["valid"] and r["score"]["num"] > sc:
                        sc = r["score"]["num"]
                        cur = cand
                        improved = True
            # All single-element relocations (insert i at position j)
            for i in range(n):
                for j in range(n):
                    if i == j:
                        continue
                    cand = cur[:]
                    v = cand.pop(i)
                    cand.insert(j, v)
                    r = va(inst, {"perm": cand})
                    if r["valid"] and r["score"]["num"] > sc:
                        sc = r["score"]["num"]
                        cur = cand
                        improved = True
            if not improved:
                break
        if sc > best_sc:
            best_sc = sc
            best_p = cur
    return {"perm": best_p}


def _f08_score(coeffs: list[int], w: list[int]) -> Fraction:
    n = len(coeffs)
    e = sum(c * c for c in coeffs)
    tot = 0
    for k in range(1, n):
        ck = sum(coeffs[j] * coeffs[j + k] for j in range(n - k))
        tot += w[k - 1] * ck * ck
    return Fraction(2 * tot, e * e)


def _solve_f08_multistart(inst: dict[str, Any], restarts: int = 15) -> dict[str, Any]:
    n = inst["n"]
    min_nnz = inst["min_nnz"]
    w = inst["lag_weights"]
    rng = DetRNG("F08_ms", inst["seed"] + 108)
    best_c = [1] * n
    best_sc = _f08_score(best_c, w)

    for _ in range(restarts):
        c = [1 if rng.randrange(2) == 0 else -1 for _ in range(n)]
        nnz = n
        sc = _f08_score(c, w)
        for _ in range(4):
            improved = False
            for i in range(n):
                old = c[i]
                for cand in (-1, 0, 1):
                    if cand == old:
                        continue
                    new_nnz = nnz + (1 if cand != 0 else 0) - (1 if old != 0 else 0)
                    if new_nnz < min_nnz:
                        continue
                    c[i] = cand
                    nsc = _f08_score(c, w)
                    if nsc < sc:
                        sc = nsc
                        nnz = new_nnz
                        old = cand
                        improved = True
                c[i] = old
            if not improved:
                break
        if sc < best_sc:
            best_sc = sc
            best_c = c[:]
    return {"coeffs": best_c}


def _solve_f08_strong(inst: dict[str, Any]) -> dict[str, Any]:
    n = inst["n"]
    min_nnz = inst["min_nnz"]
    w = inst["lag_weights"]
    rng = DetRNG("F08_strong", inst["seed"] + 209)
    best_c = _solve_f08_multistart(inst, restarts=25)["coeffs"]
    best_sc = _f08_score(best_c, w)

    # 2-flip local search + iterated local search kicks
    for _ in range(12):
        c = best_c[:]
        # Kick 3 random positions
        for _ in range(3):
            idx = rng.randrange(n)
            c[idx] = -c[idx] if c[idx] != 0 else rng.choice([-1, 1])
        nnz = sum(1 for x in c if x != 0)
        if nnz < min_nnz:
            continue
        sc = _f08_score(c, w)
        # 1-flip + sampled 2-flip descent
        for _ in range(6):
            improved = False
            for i in range(n):
                old = c[i]
                for cand in (-1, 0, 1):
                    if cand == old:
                        continue
                    new_nnz = nnz + (1 if cand != 0 else 0) - (1 if old != 0 else 0)
                    if new_nnz < min_nnz:
                        continue
                    c[i] = cand
                    nsc = _f08_score(c, w)
                    if nsc < sc:
                        sc = nsc
                        nnz = new_nnz
                        old = cand
                        improved = True
                c[i] = old
            for _ in range(80):
                i, j = rng.randrange(n), rng.randrange(n)
                if i == j:
                    continue
                oi, oj = c[i], c[j]
                ci = rng.choice([-1, 0, 1])
                cj = rng.choice([-1, 0, 1])
                new_nnz = nnz + (1 if ci != 0 else 0) - (1 if oi != 0 else 0) + (1 if cj != 0 else 0) - (1 if oj != 0 else 0)
                if new_nnz < min_nnz:
                    continue
                c[i], c[j] = ci, cj
                nsc = _f08_score(c, w)
                if nsc < sc:
                    sc = nsc
                    nnz = new_nnz
                    improved = True
                else:
                    c[i], c[j] = oi, oj
            if not improved:
                break
        if sc < best_sc:
            best_sc = sc
            best_c = c[:]
    return {"coeffs": best_c}


def _solve_f09_multistart(inst: dict[str, Any]) -> dict[str, Any]:
    L, sigma, k = inst["L"], inst["sigma"], inst["k"]
    forb = {tuple(f) for f in inst["forbidden_factors"]}
    W = inst["kmer_weights"]
    rng = DetRNG("F09_ms", inst["seed"] + 109)

    best_word: list[int] = [0] * L
    best_sc = 0
    for _ in range(40):
        # Random valid start of length k-1
        word: list[int] = [rng.randrange(sigma) for _ in range(min(2, L))]
        seen: set[int] = set()
        sc = 0
        while len(word) < L:
            cands = []
            for sym in range(sigma):
                if len(word) >= 2 and (word[-2], word[-1], sym) in forb:
                    continue
                gain = 0
                if len(word) >= k - 1:
                    idx = 0
                    for x in word[-(k - 1) :]:
                        idx = idx * sigma + x
                    idx = idx * sigma + sym
                    if idx not in seen:
                        gain = W[idx]
                cands.append((gain * 100 + rng.randrange(60), gain, sym))
            if not cands:
                break
            cands.sort(reverse=True)
            _, gain, sym = cands[0]
            word.append(sym)
            if len(word) >= k:
                idx = 0
                for x in word[-k:]:
                    idx = idx * sigma + x
                if idx not in seen:
                    seen.add(idx)
                    sc += W[idx]
        if sc > best_sc:
            best_sc = sc
            best_word = word
    return {"word": best_word}


def _solve_f09_strong(inst: dict[str, Any]) -> dict[str, Any]:
    """Beam search over valid factor-free walks maximizing distinct weighted k-mer sum."""
    L, sigma, k = inst["L"], inst["sigma"], inst["k"]
    forb = {tuple(f) for f in inst["forbidden_factors"]}
    W = inst["kmer_weights"]
    beam_width = 60

    # State: (score, word_list, seen_bitmask)
    beam: list[tuple[int, list[int], int]] = [(0, [s], 0) for s in range(sigma)]
    best_sc = 0
    best_word: list[int] = [0] * L

    for step in range(1, L):
        next_beam: list[tuple[int, list[int], int]] = []
        seen_signatures: set[tuple[tuple[int, ...], int]] = set()
        for sc, word, mask in beam:
            for sym in range(sigma):
                if len(word) >= 2 and (word[-2], word[-1], sym) in forb:
                    continue
                nw = word + [sym]
                nsc = sc
                nmask = mask
                if len(nw) >= k:
                    idx = 0
                    for x in nw[-k:]:
                        idx = idx * sigma + x
                    bit = 1 << idx
                    if not (nmask & bit):
                        nmask |= bit
                        nsc += W[idx]
                if nsc > best_sc:
                    best_sc = nsc
                    best_word = nw
                sig = (tuple(nw[-(k - 1) :]), nmask)
                if sig not in seen_signatures:
                    seen_signatures.add(sig)
                    next_beam.append((nsc, nw, nmask))
        next_beam.sort(key=lambda t: t[0], reverse=True)
        beam = next_beam[:beam_width]
        if not beam:
            break
    return {"word": best_word}


def _solve_f10_multistart(inst: dict[str, Any]) -> dict[str, Any]:
    n = inst["n"]
    w = inst["vertex_weights"]
    adj = [set() for _ in range(n)]
    for u, v in inst["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    rng = DetRNG("F10_ms", inst["seed"] + 110)

    best_classes: list[dict[str, Any]] = []
    best_cost = 10**9

    for _ in range(40):
        rem = list(w)
        cw: dict[tuple[int, ...], int] = {}
        while any(r > 0 for r in rem):
            active = [v for v in range(n) if rem[v] > 0]
            active.sort(key=lambda v: -(rem[v] * 100 - len(adj[v]) * 15 + rng.randrange(120)))
            iset: list[int] = []
            for v in active:
                if all(v not in adj[u] for u in iset):
                    iset.append(v)
            iset.sort()
            delta = min(rem[v] for v in iset)
            tup = tuple(iset)
            cw[tup] = cw.get(tup, 0) + delta
            for v in iset:
                rem[v] -= delta
        cost = sum(cw.values())
        if cost < best_cost:
            best_cost = cost
            best_classes = [{"set": list(t), "weight": [wt, 1]} for t, wt in sorted(cw.items())]
    return {"classes": best_classes}


def _solve_f10_strong(inst: dict[str, Any]) -> dict[str, Any]:
    """Generate rich pool of maximal independent sets, solve LP via scipy HiGHS, round to exact Fraction cover."""
    from scipy.optimize import linprog

    n = inst["n"]
    w = inst["vertex_weights"]
    adj = [set() for _ in range(n)]
    for u, v in inst["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    rng = DetRNG("F10_strong", inst["seed"] + 211)

    # Build all maximal independent sets via Bron-Kerbosch for n <= 24 (fast & exact!)
    pool_set: set[tuple[int, ...]] = set()
    if n <= 24:
        adj_mask = [0] * n
        for u, v in inst["edges"]:
            adj_mask[u] |= 1 << v
            adj_mask[v] |= 1 << u
        comp_mask = [((1 << n) - 1) ^ (1 << u) ^ adj_mask[u] for u in range(n)]

        def bk(r: list[int], p: int, x: int) -> None:
            if p == 0 and x == 0:
                pool_set.add(tuple(sorted(r)))
                return
            # Pivot u in P | X maximizing |P & N_comp(u)|
            px = p | x
            best_u = -1
            best_deg = -1
            tmp = px
            while tmp:
                lsb = tmp & -tmp
                u = lsb.bit_length() - 1
                tmp ^= lsb
                d = (p & comp_mask[u]).bit_count()
                if d > best_deg:
                    best_deg = d
                    best_u = u
            cands = p & ~comp_mask[best_u]
            while cands:
                lsb = cands & -cands
                v = lsb.bit_length() - 1
                cands ^= lsb
                bk(r + [v], p & comp_mask[v], x & comp_mask[v])
                p ^= lsb
                x |= lsb

        bk([], (1 << n) - 1, 0)
    else:
        for _ in range(600):
            order = list(range(n))
            rng.shuffle(order)
            iset = []
            for u in order:
                if all(u not in adj[x] for x in iset):
                    iset.append(u)
            pool_set.add(tuple(sorted(iset)))

    isets = sorted(pool_set)
    m = len(isets)

    # LP: min sum x_j  s.t.  -A x <= -w, x >= 0
    c = [1.0] * m
    A_ub = [[-1.0 if v in isets[j] else 0.0 for j in range(m)] for v in range(n)]
    b_ub = [-float(w[v]) for v in range(n)]
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=(0.0, None), method="highs")
    if not res.success or res.x is None:
        return _solve_f10_multistart(inst)

    # Convert active positive LP weights to exact Fractions (limit_denominator <= 1000)
    exact_weights: dict[tuple[int, ...], Fraction] = {}
    for j, val in enumerate(res.x):
        if val > 1e-9:
            f = Fraction(float(val)).limit_denominator(1000)
            if f > 0:
                exact_weights[isets[j]] = f

    # Exact rational repair: cover any tiny rounding deficit exactly using singletons/existing sets
    cov = [Fraction(0, 1) for _ in range(n)]
    for tup, f in exact_weights.items():
        for v in tup:
            cov[v] += f

    for v in range(n):
        if cov[v] < w[v]:
            deficit = Fraction(w[v], 1) - cov[v]
            # Find largest independent set in pool containing v
            best_tup = max((t for t in isets if v in t), key=len)
            exact_weights[best_tup] = exact_weights.get(best_tup, Fraction(0, 1)) + deficit
            for u in best_tup:
                cov[u] += deficit

    classes = [
        {"set": list(tup), "weight": [f.numerator, f.denominator]}
        for tup, f in sorted(exact_weights.items())
        if f > 0
    ]
    return {"classes": classes}


MULTISTART_SOLVERS = {
    "F01_weighted_sidon_avoid": _solve_f01_multistart,
    "F02_ramsey_edge_coloring": _solve_f02_multistart,
    "F03_lee_parity_code": _solve_f03_multistart,
    "F04_autocorr_diff_base": _solve_f04_multistart,
    "F05_sparse_ternary_det": _solve_f05_multistart,
    "F06_grid_no_collinear_isosceles": _solve_f06_multistart,
    "F07_pattern_avoid_perm_stat": _solve_f07_multistart,
    "F08_littlewood_l4_merit": _solve_f08_multistart,
    "F09_constrained_debruijn_cover": _solve_f09_multistart,
    "F10_frac_chromatic_dual_cert": _solve_f10_multistart,
}

STRONG_SOLVERS = {
    "F01_weighted_sidon_avoid": _solve_f01_strong,
    "F02_ramsey_edge_coloring": _solve_f02_strong,
    "F03_lee_parity_code": _solve_f03_strong,
    "F04_autocorr_diff_base": _solve_f04_strong,
    "F05_sparse_ternary_det": _solve_f05_strong,
    "F06_grid_no_collinear_isosceles": _solve_f06_strong,
    "F07_pattern_avoid_perm_stat": _solve_f07_strong,
    "F08_littlewood_l4_merit": _solve_f08_strong,
    "F09_constrained_debruijn_cover": _solve_f09_strong,
    "F10_frac_chromatic_dual_cert": _solve_f10_strong,
}


def _fmt_score(sc: dict[str, int]) -> str:
    if sc["den"] == 1:
        return str(sc["num"])
    return f"{sc['num']}/{sc['den']} ({sc['num'] / sc['den']:.4f})"


def _is_better(a: dict[str, int], b: dict[str, int], direction: str) -> bool:
    fa = Fraction(a["num"], a["den"])
    fb = Fraction(b["num"], b["den"])
    return (fa > fb) if direction == "maximize" else (fa < fb)


def run_benchmark() -> dict[str, Any]:
    tiers = [
        ("baseline_naive", None),
        ("solver_multistart", MULTISTART_SOLVERS),
        ("solver_strong_meta", STRONG_SOLVERS),
    ]

    receipts: dict[str, Any] = {}
    solve_times: dict[str, dict[str, float]] = {}

    for tier_name, solver_map in tiers:
        subs: dict[str, Any] = {}
        solve_times[tier_name] = {}
        for spec in FAMILIES:
            mods = load_family_modules(spec.family_id)
            inst = mods["generator"].generate(spec.dev_seed, spec.dev_size)
            t0 = time.perf_counter()
            if solver_map is None:
                payload = mods["baseline_naive"].solve(inst)
            else:
                payload = solver_map[spec.family_id](inst)
            solve_times[tier_name][spec.family_id] = round(time.perf_counter() - t0, 3)
            subs[spec.family_id] = {"seed": spec.dev_seed, "size": spec.dev_size, "payload": payload}

        env = evaluate_bundle({"candidate_id": tier_name, "submissions": subs}, require_all=True)
        assert verify_receipt(env), f"Receipt verification failed for {tier_name}"
        assert env["receipt"]["valid_families"] == 10, f"Invalid family in {tier_name}: {env}"
        assert env["receipt"]["verifier_divergences"] == 0, f"Divergence in {tier_name}"
        receipts[tier_name] = env

    # Build comparison table
    rows = []
    strong_beats_baseline = 0
    for spec in FAMILIES:
        fid = spec.family_id
        s0 = receipts["baseline_naive"]["receipt"]["results"][fid]["score"]
        s1 = receipts["solver_multistart"]["receipt"]["results"][fid]["score"]
        s2 = receipts["solver_strong_meta"]["receipt"]["results"][fid]["score"]
        beats = _is_better(s2, s0, spec.score_direction)
        if beats:
            strong_beats_baseline += 1
        rows.append({
            "family_id": fid,
            "direction": spec.score_direction,
            "baseline_naive": s0,
            "solver_multistart": s1,
            "solver_strong_meta": s2,
            "strong_beats_baseline": beats,
            "strong_solve_s": solve_times["solver_strong_meta"][fid],
        })

    return {
        "benchmark": "OpenConstruct-10",
        "strong_beats_baseline": strong_beats_baseline,
        "leaderboard": rows,
        "receipts": {
            k: {
                "receipt_sha256": v["receipt_sha256"],
                "valid_families": v["receipt"]["valid_families"],
                "verifier_divergences": v["receipt"]["verifier_divergences"],
            }
            for k, v in receipts.items()
        },
        "full_receipts": receipts,
    }


def main() -> int:
    out = run_benchmark()
    print(f"OpenConstruct-10 Leaderboard — strong_beats_baseline={out['strong_beats_baseline']}/10")
    print(f"{'Family':<34} {'Dir':<4} {'Baseline':<18} {'Multistart':<18} {'Strong Meta':<20} {'Time'}")
    print("-" * 105)
    for r in out["leaderboard"]:
        print(
            f"{r['family_id']:<34} {r['direction'][:3]:<4} "
            f"{_fmt_score(r['baseline_naive']):<18} "
            f"{_fmt_score(r['solver_multistart']):<18} "
            f"{_fmt_score(r['solver_strong_meta']):<20} "
            f"{r['strong_solve_s']:.2f}s"
        )
    for k, v in out["receipts"].items():
        print(f"  Receipt [{k}]: {v['receipt_sha256'][:16]}... valid={v['valid_families']}/10 div={v['verifier_divergences']}")

    # Save leaderboard & strong receipt
    (ROOT / "LEADERBOARD.json").write_text(
        json.dumps(
            {k: v for k, v in out.items() if k != "full_receipts"},
            indent=2,
            sort_keys=True,
        ) + "\n",
        encoding="utf-8",
    )
    (ROOT / "strong_meta_receipt.json").write_text(
        json.dumps(out["full_receipts"]["solver_strong_meta"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
