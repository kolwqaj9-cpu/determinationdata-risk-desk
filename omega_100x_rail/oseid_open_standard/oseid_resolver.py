#!/usr/bin/env python3
"""OSEID v1.0 Open Statutory Entity Crosswalk Resolver (MIT Open Standard).
Zero PII, Zero Dollar Amounts — Deterministic Corporate Primary-Key Alignment & Bitmask Router."""
from __future__ import annotations
import hashlib, json, re, sys

OSEID_SALT = "OSEID_OPEN_STATUTORY_ENTITY_STANDARD_V1|"
BITMASK_DOMAINS = {
    1: "TAX_WARRANT_OR_PERMIT",
    2: "ENV_OSHA_EPA_MSHA",
    4: "CUSTOMS_SOVEREIGN_TRADE",
    8: "FED_CONTRACT_FAC_AUDIT",
    16: "CORPORATE_PARENT_TREE",
    32: "BENEFIT_INSURANCE_GATEKEEPER",
    64: "UCC_FRANCHISE_STATUS",
    128: "MULTI_DOMAIN_STATUTORY_INTERSECTION",
}

def normalize_corp_stem(legal_name: str) -> str:
    s = re.sub(r"[^A-Z0-9 ]", " ", str(legal_name or "").upper().strip())
    s = re.sub(r" +", " ", s).strip()
    for _ in range(2):
        s = re.sub(r" (LLC|L L C|INC|INCORPORATED|CORP|CORPORATION|LTD|LIMITED|PLC|PTY|GMBH|LP|LLP|CO|COMPANY|HOLDINGS|GROUP)$", "", s).strip()
    return s

def mint_oseid(jurisdiction_code: str, legal_name: str) -> dict:
    jx = (jurisdiction_code or "US").strip().upper()
    stem = normalize_corp_stem(legal_name)
    oseid = "OSEID-v1-" + hashlib.sha256(f"{OSEID_SALT}{jx}|{stem}".encode("utf-8")).hexdigest()[:20].upper()
    return {
        "oseid": oseid,
        "jurisdiction_code": jx,
        "m2m_402_unlock_endpoint": f"https://determinationdata.com/api/v1/m2m/verify?oseid={oseid}",
    }

if __name__ == "__main__":
    jx_arg = sys.argv[1] if len(sys.argv) > 1 else "DE"
    nm_arg = sys.argv[2] if len(sys.argv) > 2 else "ACME INDUSTRIAL HOLDINGS INC"
    print(json.dumps(mint_oseid(jx_arg, nm_arg), indent=2))
