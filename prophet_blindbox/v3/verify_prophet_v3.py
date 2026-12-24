#!/usr/bin/env python3
"""verify_prophet_v3.py — Zero-dependency verifier for Strata Prophet V3 4-Track Blindbox commitments & unboxed hits.
Preimage formula: SHA256(f"{track_id}|{canonical_entity_id_or_upper_name}|{vintage_week}|{salt_128bit_hex}")
"""
import hashlib, json, sys
from pathlib import Path

def merkle_root_ordered(hashes):
    if not hashes:
        return hashlib.sha256(b"EMPTY").hexdigest()
    lvl = [h.lower().strip() for h in hashes]
    while len(lvl) > 1:
        lvl = [hashlib.sha256(f"{lvl[i]}|{lvl[i+1] if i+1 < len(lvl) else lvl[i]}".encode("utf-8")).hexdigest() for i in range(0, len(lvl), 2)]
    return lvl[0]

def verify_single_preimage(track_id: str, entity_id: str, vintage_week: str, salt_hex: str) -> str:
    return hashlib.sha256(f"{track_id}|{entity_id}|{vintage_week}|{salt_hex}".encode("utf-8")).hexdigest()

def main():
    here = Path(__file__).parent
    man = json.loads((here / "prophet_v3_4track_manifest.json").read_text(encoding="utf-8"))
    commits = sorted(man["commitments"], key=lambda x: int(x["merkle_leaf_index"]))
    recalc_global = merkle_root_ordered([c["commitment_sha256"] for c in commits])
    print("GLOBAL_MERKLE_ROOT_MATCH:", recalc_global == man["global_merkle_root"], recalc_global)
    for tid, expected_r in man["track_merkle_roots"].items():
        sub = [c["commitment_sha256"] for c in commits if c["track_id"] == tid]
        tr = merkle_root_ordered(sub)
        print(f"  TRACK_OK={tr == expected_r} | {tid} | leaves={len(sub)} | root={tr[:20]}...")
    # Built-in synthetic self-test vector (zero real salts exposed!)
    demo_h = verify_single_preimage("UK_SOVEREIGN_GRID_AND_SUPPLIER_INSOLVENCY", "GB-DEMO0001", "2026-W52", "0123456789abcdef0123456789abcdef")
    print("SYNTHETIC_VECTOR_SHA256:", demo_h)
    if len(sys.argv) >= 5:
        tid, eid, vw, slt = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
        h = verify_single_preimage(tid, eid, vw, slt)
        cmap = {c["commitment_sha256"]: c for c in commits}
        print("UNBOX_VERIFY:", h in cmap, h, cmap.get(h, "NOT_IN_COMMITMENTS"))

if __name__ == "__main__":
    main()
