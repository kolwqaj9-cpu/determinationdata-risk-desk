#!/usr/bin/env python3
"""verify_blindbox.py (V2 Per-Entity Salt) — Independently verify Merkle Root and any unboxed (company, individual_salt) proof."""
import hashlib, json, re, sys
from pathlib import Path

SUFFIX_RX = re.compile(r"\b(?:INC|INCORPORATED|LLC|LLP|LTD|LIMITED|CORP|CORPORATION|CO|COMPANY|GMBH|BV|NV|AS|ASA|PLC|UK|HOLDINGS|GROUP|THE)\b\.?", re.I)

def norm_stem(raw: str) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", SUFFIX_RX.sub(" ", str(raw or "").upper())).strip()

def merkle_root(hashes):
    lvl = sorted(hashes)
    while len(lvl) > 1:
        lvl = [hashlib.sha256((lvl[i] + "|" + (lvl[i+1] if i+1 < len(lvl) else lvl[i])).encode()).hexdigest() for i in range(0, len(lvl), 2)]
    return lvl[0] if lvl else ""

def main():
    doc = json.loads((Path(__file__).parent / "prophet_blindbox_202612.json").read_text(encoding="utf-8"))
    cmap = {e["commitment_sha256"]: e for e in doc["commitments"]}
    recalc = merkle_root(list(cmap.keys()))
    print("MERKLE_ROOT_MATCH:", recalc == doc["merkle_root_sha256"], recalc[:24])
    if len(sys.argv) >= 3:
        nm, indiv_salt = sys.argv[1], sys.argv[2]
        h = hashlib.sha256((indiv_salt + "::" + norm_stem(nm)).encode("utf-8")).hexdigest()
        print(nm, "-> VERIFIED_UNBOXING:" if h in cmap else "-> NOT_MATCHED", cmap.get(h, ""))

if __name__ == "__main__":
    main()
