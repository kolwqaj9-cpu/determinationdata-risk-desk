#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""supplier_risk_radar_mcp.py — Zero-dependency Zero-Leak Supplier Risk Radar (CLI & MCP tool).
Anti-enumeration: hashes ONLY normalized corporate stems with public salt 'STRATA_RADAR_V1::' (zero bare DOT/short numeric IDs).
"""
import hashlib, json, re, sys
from pathlib import Path

PUBLIC_SALT = "STRATA_RADAR_V1::"
SUFFIX_RX = re.compile(r"\b(?:INC|INCORPORATED|LLC|LLP|LTD|LIMITED|CORP|CORPORATION|CO|COMPANY|GMBH|BV|NV|AS|ASA|PLC|UK|HOLDINGS|GROUP|THE)\b\.?", re.I)

def norm_stem(raw: str) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", SUFFIX_RX.sub(" ", str(raw or "").upper())).strip()

def salted_hash20(raw: str) -> str:
    st = norm_stem(raw)
    return "" if (len(st) < 5 or st.isdigit()) else hashlib.sha256((PUBLIC_SALT + st).encode("utf-8")).hexdigest()[:20]

def scan_names(names, index_path="radar_hash_index.json"):
    idx = json.loads(Path(index_path).read_text(encoding="utf-8")).get("index", {})
    hits = []
    for nm in names[:100]:
        h = salted_hash20(nm)
        if h and h in idx:
            m = idx[h]
            ice = m.get("i") or "DD-ICE149-EVADER-13"
            hits.append({
                "query_name": nm.strip(), "severity": m["s"], "agencies_crossed": m["a"],
                "risk_tags": m["t"], "exposure_band": m["e"],
                "icebreaker_149_url": f"https://determinationdata.com/checkout/mor?sku={ice}&src=sidecar_mcp",
                "full_1980_url": f"https://determinationdata.com/checkout/mor?sku={m['k']}&src=sidecar_mcp",
            })
    return {"scanned": min(100, len(names)), "hits_count": len(hits), "hits": hits}

if __name__ == "__main__":
    p = Path(__file__).parent / "radar_hash_index.json"
    nms = [x.strip() for x in sys.argv[1:] if x.strip()] or ["R S MOWERY & SONS INC", "TURNER ELECTRIC COMPANY, INC", "G & F TRUCKING INC", "NORTHBRIDGE BAKERY LLC", "PINEVIEW DENTAL CLINIC", "LAKEFRONT BOOKSHOP INC", "CEDAR PARK FLORIST LLC", "MAPLE RIDGE HARDWARE CO"]
    print(json.dumps(scan_names(nms, str(p)), indent=2, ensure_ascii=False))
