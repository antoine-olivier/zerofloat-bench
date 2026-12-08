"""Unified OpenConstruct-10 evaluation harness (100% Python stdlib).

Evaluates a JSON submission bundle across all 10 families using BOTH verifier_a
and verifier_b, enforces zero divergence, and emits a canonical SHA-256 receipt
(verify-receipts compatible).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from families.registry import FAMILIES, FAMILY_MAP, load_family_modules


def canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")


def _reject_json_constant(val: str) -> Any:
    raise ValueError(f"Non-standard JSON constant forbidden: {val}")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON key forbidden: {k!r}")
        out[k] = v
    return out


def strict_json_loads(text: str) -> Any:
    """Fail-closed JSON parser rejecting NaN/Infinity and duplicate object keys."""
    return json.loads(
        text,
        parse_constant=_reject_json_constant,
        object_pairs_hook=_reject_duplicate_keys,
    )


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def evaluate_bundle(bundle: dict[str, Any], require_all: bool = False) -> dict[str, Any]:
    """Evaluate a submission bundle:
    {
      "candidate_id": "...",
      "submissions": {
        "F01_weighted_sidon_avoid": {"seed": 1001, "size": 60, "payload": {...}},
        ...
      }
    }
    """
    if type(bundle) is not dict:
        raise ValueError("bundle must be a JSON object")
    candidate_id = bundle.get("candidate_id", "unnamed")
    if type(candidate_id) is not str or not candidate_id:
        raise ValueError("candidate_id must be a non-empty string")
    subs = bundle.get("submissions")
    if type(subs) is not dict:
        raise ValueError("bundle['submissions'] must be a dict")

    if require_all:
        missing = [f.family_id for f in FAMILIES if f.family_id not in subs]
        if missing:
            raise ValueError(f"Missing families in bundle: {missing}")

    per_family: dict[str, Any] = {}
    valid_count = 0
    divergence_count = 0

    for fam_id, entry in sorted(subs.items()):
        if fam_id not in FAMILY_MAP:
            per_family[fam_id] = {"valid": False, "score": None, "reason": "unknown family_id"}
            continue
        if type(entry) is not dict or not {"seed", "size", "payload"}.issubset(entry.keys()):
            per_family[fam_id] = {"valid": False, "score": None, "reason": "entry must contain seed, size, payload"}
            continue

        mods = load_family_modules(fam_id)
        inst = mods["generator"].generate(entry["seed"], entry["size"])
        payload = entry["payload"]

        t0 = time.perf_counter()
        ra = mods["verifier_a"].verify(inst, payload)
        dt_a_ms = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        rb = mods["verifier_b"].verify(inst, payload)
        dt_b_ms = (time.perf_counter() - t1) * 1000.0

        diverged = (ra["valid"] != rb["valid"]) or (ra["score"] != rb["score"])
        if diverged:
            divergence_count += 1

        if ra["valid"] and not diverged:
            valid_count += 1

        per_family[fam_id] = {
            "seed": entry["seed"],
            "size": entry["size"],
            "instance_sha256": sha256_hex(canonical_json_bytes(inst)),
            "payload_sha256": sha256_hex(canonical_json_bytes(payload)),
            "score_direction": inst["score_direction"],
            "valid": bool(ra["valid"] and not diverged),
            "score": None if diverged else ra["score"],
            "reason": "VERIFIER_DIVERGENCE" if diverged else ra["reason"],
            "diverged": diverged,
            "verifier_a_ms": round(dt_a_ms, 3),
            "verifier_b_ms": round(dt_b_ms, 3),
        }

    receipt_body = {
        "schema": "openconstruct-10.receipt.v1",
        "benchmark": "OpenConstruct-10",
        "candidate_id": candidate_id,
        "evaluated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "evaluated_families": len(per_family),
        "valid_families": valid_count,
        "verifier_divergences": divergence_count,
        "results": per_family,
    }
    receipt_sha256 = sha256_hex(canonical_json_bytes(receipt_body))
    return {
        "receipt": receipt_body,
        "receipt_sha256": receipt_sha256,
    }


def verify_receipt(envelope: dict[str, Any]) -> bool:
    """Verify canonical SHA-256 integrity of an emitted receipt envelope."""
    if type(envelope) is not dict or set(envelope.keys()) != {"receipt", "receipt_sha256"}:
        return False
    expected = sha256_hex(canonical_json_bytes(envelope["receipt"]))
    return envelope["receipt_sha256"] == expected


def build_baseline_bundle() -> dict[str, Any]:
    """Generate a full 10-family dev bundle using each family's honest naive baseline."""
    subs: dict[str, Any] = {}
    for spec in FAMILIES:
        mods = load_family_modules(spec.family_id)
        inst = mods["generator"].generate(spec.dev_seed, spec.dev_size)
        payload = mods["baseline_naive"].solve(inst)
        subs[spec.family_id] = {
            "seed": spec.dev_seed,
            "size": spec.dev_size,
            "payload": payload,
        }
    return {"candidate_id": "openconstruct10-naive-baseline", "submissions": subs}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OpenConstruct-10 unified evaluation harness")
    parser.add_argument("--input", type=Path, help="Path to submission bundle JSON")
    parser.add_argument("--output", type=Path, help="Path to write signed SHA-256 receipt JSON")
    parser.add_argument("--run-baseline", action="store_true", help="Build and evaluate naive baseline bundle")
    parser.add_argument("--verify-receipt", type=Path, help="Verify an existing receipt JSON file")
    args = parser.parse_args(argv)

    if args.verify_receipt:
        env = strict_json_loads(args.verify_receipt.read_text(encoding="utf-8"))
        ok = verify_receipt(env)
        print(json.dumps({"receipt_valid": ok, "receipt_sha256": env.get("receipt_sha256")}))
        return 0 if ok else 1

    if args.run_baseline:
        bundle = build_baseline_bundle()
    elif args.input:
        bundle = strict_json_loads(args.input.read_text(encoding="utf-8"))
    else:
        parser.error("Provide --input <file> or --run-baseline or --verify-receipt <file>")

    envelope = evaluate_bundle(bundle, require_all=args.run_baseline)
    out_text = json.dumps(envelope, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(out_text, encoding="utf-8")
    else:
        print(out_text)
    return 0 if envelope["receipt"]["verifier_divergences"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
