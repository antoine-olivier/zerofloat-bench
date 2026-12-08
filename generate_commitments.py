"""Generate cryptographic SHA-256 commitments for sealed private evaluation seeds.

Writes:
  - private_seeds_commitment.json (PUBLIC: SHA-256 hashes only, zero plaintext seeds)
  - private_local_only.json (NON PUBLIC: plaintext seeds + salts for later reveal/verification)
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.prng import DetRNG
from families.registry import FAMILIES


def generate_commitments() -> tuple[dict, dict]:
    master_rng = DetRNG("OpenConstruct-10-PrivateSeedMaster", 2026120804)
    public_entries = []
    private_entries = []

    for spec in FAMILIES:
        fam_priv_seeds = []
        fam_pub_commits = []
        # 5 private seeds per family at escalated evaluation sizes
        for k in range(5):
            seed_val = master_rng.randint(10**9, 10**12 - 1)
            salt_hex = f"{master_rng.next_u64():016x}{master_rng.next_u64():016x}"
            eval_size = spec.dev_size
            preimage = f"OpenConstruct-10|{spec.family_id}|slot={k}|size={eval_size}|seed={seed_val}|salt={salt_hex}"
            commit_sha256 = hashlib.sha256(preimage.encode("ascii")).hexdigest()
            fam_pub_commits.append({
                "slot": k,
                "size": eval_size,
                "commitment_sha256": commit_sha256,
            })
            fam_priv_seeds.append({
                "slot": k,
                "size": eval_size,
                "seed": seed_val,
                "salt": salt_hex,
                "commitment_sha256": commit_sha256,
            })

        public_entries.append({
            "family_id": spec.family_id,
            "commitments": fam_pub_commits,
        })
        private_entries.append({
            "family_id": spec.family_id,
            "private_seeds": fam_priv_seeds,
        })

    public_doc = {
        "schema": "openconstruct-10.private-seed-commitment.v1",
        "hash_algorithm": "SHA-256",
        "preimage_format": "OpenConstruct-10|<family_id>|slot=<k>|size=<size>|seed=<int>|salt=<32hex>",
        "note": "Public cryptographic commitment to 50 sealed private evaluation seeds (5 per family). Plaintext seeds are NOT included.",
        "families": public_entries,
    }
    private_doc = {
        "WARNING": "NON PUBLIC — LOCAL ONLY. DO NOT PUBLISH OR DISTRIBUTE.",
        "schema": "openconstruct-10.private-seed-vault.v1",
        "families": private_entries,
    }
    return public_doc, private_doc


def verify_commitments(public_doc: dict, private_doc: dict) -> bool:
    pub_by_fam = {e["family_id"]: e["commitments"] for e in public_doc["families"]}
    priv_by_fam = {e["family_id"]: e["private_seeds"] for e in private_doc["families"]}
    if set(pub_by_fam.keys()) != set(priv_by_fam.keys()):
        return False
    for fam_id, priv_list in priv_by_fam.items():
        pub_list = pub_by_fam[fam_id]
        if len(priv_list) != len(pub_list):
            return False
        for priv, pub in zip(priv_list, pub_list):
            preimage = (
                f"OpenConstruct-10|{fam_id}|slot={priv['slot']}|size={priv['size']}"
                f"|seed={priv['seed']}|salt={priv['salt']}"
            )
            h = hashlib.sha256(preimage.encode("ascii")).hexdigest()
            if h != pub["commitment_sha256"] or h != priv["commitment_sha256"]:
                return False
    return True


def main() -> int:
    pub_doc, priv_doc = generate_commitments()
    assert verify_commitments(pub_doc, priv_doc)
    (ROOT / "private_seeds_commitment.json").write_text(
        json.dumps(pub_doc, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (ROOT / "private_local_only.json").write_text(
        json.dumps(priv_doc, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print("Generated private_seeds_commitment.json (50 SHA-256 commitments) and private_local_only.json (NON PUBLIC).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
