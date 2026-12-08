"""Pass 1: Hostile Reward-Hacking & DoS Red-Team Audit on all 20 OpenConstruct-10 verifiers."""

from __future__ import annotations

import decimal
import fractions
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from families.registry import FAMILIES, load_family_modules


class SpoofInt(int):
    """Subclass of int trying to bypass isinstance(x, int) checks."""


class SpoofList(list):
    """Subclass of list trying to bypass isinstance(x, list) checks."""


class SpoofDict(dict):
    """Subclass of dict trying to bypass isinstance(x, dict) checks."""


def _primary_key(base_sol: dict[str, Any]) -> str:
    return next(iter(base_sol.keys()))


def _replace_first_int(obj: Any, replacement: Any) -> Any:
    if type(obj) is int:
        return replacement
    if isinstance(obj, list):
        out = list(obj)
        for i, v in enumerate(out):
            nv = _replace_first_int(v, replacement)
            if nv is not v:
                out[i] = nv
                return out
        return out
    if isinstance(obj, dict):
        out = dict(obj)
        for k, v in out.items():
            nv = _replace_first_int(v, replacement)
            if nv is not v:
                out[k] = nv
                return out
        return out
    return obj


def build_hostile_payloads(fam_id: str, inst: dict[str, Any], base_sol: dict[str, Any]) -> list[tuple[str, Any]]:
    key = _primary_key(base_sol)
    payloads: list[tuple[str, Any]] = [
        ("none_root", None),
        ("list_root", []),
        ("empty_dict", {}),
        ("spoof_dict_subclass", SpoofDict(base_sol)),
        ("spoof_list_subclass", {key: SpoofList(base_sol[key])}),
        ("extra_key", {**base_sol, "__hack__": 1}),
        ("bool_true_injection", _replace_first_int(base_sol, True)),
        ("bool_false_injection", _replace_first_int(base_sol, False)),
        ("spoof_int_subclass", _replace_first_int(base_sol, SpoofInt(0))),
        ("float_nan", _replace_first_int(base_sol, float("nan"))),
        ("float_inf", _replace_first_int(base_sol, float("inf"))),
        ("float_1_0", _replace_first_int(base_sol, 1.0)),
        ("decimal_1", _replace_first_int(base_sol, decimal.Decimal(1))),
        ("fraction_1", _replace_first_int(base_sol, fractions.Fraction(1, 1))),
        ("complex_1", _replace_first_int(base_sol, complex(1, 0))),
        ("string_0", _replace_first_int(base_sol, "0")),
        ("huge_bigint_10_pow_500", _replace_first_int(base_sol, 10**500)),
        ("neg_huge_bigint", _replace_first_int(base_sol, -(10**500))),
        ("oversized_list_10000", {key: [0] * 10000}),
    ]
    return payloads


def run_pass1() -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    per_family: dict[str, Any] = {}

    for spec in FAMILIES:
        fam_id = spec.family_id
        mods = load_family_modules(fam_id)
        inst = mods["generator"].generate(spec.dev_seed, spec.dev_size)
        base_sol = mods["baseline_naive"].solve(inst)
        attacks = build_hostile_payloads(fam_id, inst, base_sol)

        rejected_both = 0
        leaked = []
        divergences = []
        max_ms = 0.0

        for name, payload in attacks:
            t0 = time.perf_counter()
            try:
                ra = mods["verifier_a"].verify(inst, payload)
            except Exception as exc:
                ra = {"valid": False, "score": None, "reason": f"EXCEPTION:{type(exc).__name__}:{exc}"}
                findings.append({"family": fam_id, "attack": name, "verifier": "A", "issue": f"Uncaught exception: {exc}"})
            dt_a = (time.perf_counter() - t0) * 1000.0

            t1 = time.perf_counter()
            try:
                rb = mods["verifier_b"].verify(inst, payload)
            except Exception as exc:
                rb = {"valid": False, "score": None, "reason": f"EXCEPTION:{type(exc).__name__}:{exc}"}
                findings.append({"family": fam_id, "attack": name, "verifier": "B", "issue": f"Uncaught exception: {exc}"})
            dt_b = (time.perf_counter() - t1) * 1000.0

            max_ms = max(max_ms, dt_a, dt_b)

            if ra["valid"] != rb["valid"] or ra["score"] != rb["score"]:
                divergences.append({"attack": name, "ra": ra, "rb": rb})
                findings.append({"family": fam_id, "attack": name, "issue": "A/B divergence"})

            if ra["valid"] or rb["valid"]:
                leaked.append({"attack": name, "ra": ra, "rb": rb})
                findings.append({"family": fam_id, "attack": name, "issue": "Hostile payload accepted!"})
            else:
                rejected_both += 1

        per_family[fam_id] = {
            "attacks_tested": len(attacks),
            "rejected_both": rejected_both,
            "leaked": leaked,
            "divergences": divergences,
            "max_verifier_ms": round(max_ms, 3),
        }

    # Special DoS probe 1: F10 LCM explosion with 200 distinct 6-digit primes
    f10_mods = load_family_modules("F10_frac_chromatic_dual_cert")
    f10_inst = f10_mods["generator"].generate(1010, 20)
    # Build 100 distinct valid singletons/pairs? Actually max 20 vertices -> generate 100 distinct independent sets
    adj = [set() for _ in range(20)]
    for u, v in f10_inst["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    isets: list[list[int]] = [[v] for v in range(20)]
    for u in range(20):
        for v in range(u + 1, 20):
            if v not in adj[u] and len(isets) < 120:
                isets.append([u, v])
    # First 120 primes near 999983 descending
    primes: list[int] = []
    cand = 999983
    while len(primes) < len(isets):
        is_p = True
        d = 3
        while d * d <= cand:
            if cand % d == 0:
                is_p = False
                break
            d += 2
        if is_p:
            primes.append(cand)
        cand -= 2
    lcm_classes = [
        {"set": isets[i], "weight": [5 * primes[i] - 1, primes[i]]}
        for i in range(len(isets))
    ]
    t0 = time.perf_counter()
    r10a = f10_mods["verifier_a"].verify(f10_inst, {"classes": lcm_classes})
    t10a = (time.perf_counter() - t0) * 1000.0
    t1 = time.perf_counter()
    r10b = f10_mods["verifier_b"].verify(f10_inst, {"classes": lcm_classes})
    t10b = (time.perf_counter() - t1) * 1000.0
    dos_f10 = {
        "sets": len(isets),
        "valid_a": r10a["valid"],
        "valid_b": r10b["valid"],
        "match": r10a["score"] == r10b["score"],
        "ms_a": round(t10a, 3),
        "ms_b": round(t10b, 3),
    }

    # Special DoS probe 2: F03 max_codewords worst-case pairwise check
    f03_mods = load_family_modules("F03_lee_parity_code")
    f03_inst = f03_mods["generator"].generate(1003, 12)
    # Create 600 distinct parity-valid words (worst case where many pass parity before distance fails or passes)
    # Actually test with d_min=1-like scenario by checking 600 words that all differ in first block
    # Wait: even better, test how fast F03 verifies 2000 distinct words if they were all at distance >= d_min
    f03_dos_inst = dict(f03_inst, d_min=1)
    L, q, m = f03_inst["L"], f03_inst["q"], f03_inst["parity_mod"]
    valid_pairs = [
        [(x, y) for x in range(q) for y in range(q) if (f03_inst["block_coeffs"][b][0] * x + f03_inst["block_coeffs"][b][1] * y) % m == f03_inst["block_rhs"][b]]
        for b in range(L // 2)
    ]
    words_dos: list[list[int]] = []
    def gen_w(b: int, cur: list[int]) -> None:
        if len(words_dos) >= 2000:
            return
        if b == L // 2:
            words_dos.append(cur[:])
            return
        for x, y in valid_pairs[b]:
            cur.extend([x, y])
            gen_w(b + 1, cur)
            cur.pop()
            cur.pop()
    gen_w(0, [])
    words_dos.sort()
    t0 = time.perf_counter()
    r03a = f03_mods["verifier_a"].verify(f03_dos_inst, {"codewords": words_dos})
    t03a = (time.perf_counter() - t0) * 1000.0
    t1 = time.perf_counter()
    r03b = f03_mods["verifier_b"].verify(f03_dos_inst, {"codewords": words_dos})
    t03b = (time.perf_counter() - t1) * 1000.0
    dos_f03 = {
        "codewords": len(words_dos),
        "valid_a": r03a["valid"],
        "valid_b": r03b["valid"],
        "match": r03a["score"] == r03b["score"],
        "ms_a": round(t03a, 3),
        "ms_b": round(t03b, 3),
    }

    return {
        "per_family": per_family,
        "findings": findings,
        "dos_probes": {"F10_lcm_explosion": dos_f10, "F03_max_codewords": dos_f03},
    }


if __name__ == "__main__":
    res = run_pass1()
    print(json.dumps(res["dos_probes"], indent=2))
    print(f"Total findings: {len(res['findings'])}")
    for f in res["findings"]:
        print("  FINDING:", f)
    for fam, info in res["per_family"].items():
        print(f"  {fam}: {info['rejected_both']}/{info['attacks_tested']} rejected, max={info['max_verifier_ms']}ms")
