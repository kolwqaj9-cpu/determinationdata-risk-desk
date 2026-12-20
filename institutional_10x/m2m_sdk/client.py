# -*- coding: utf-8 -*-
"""Zero-upload OMGBLM57 local blind-match & HTTP-402 metered M2M statutory evidence client."""
from __future__ import annotations
import hashlib, json, os, re, struct, sys, urllib.error, urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

BLOOM_MAGIC = b"OMGBLM57"
BLOOM_SALT = "OMEGA_WB_1464DA56_T0_REDFLAG_SALT_V1|"
DEFAULT_GATEWAY = "https://determinationdata.com"

M2M_PREPAID_TIERS = {
    "M2M_MONTHLY_2500": {
        "price_usd": 2500,
        "billing_cycle": "monthly_auto_renew",
        "included_unlocks": 100,
        "mor_checkout_url": "https://determinationdata.com/oem.html?sku=M2M_TIER_MONTHLY_2500",
        "wire_memo": "AWX-M2M-MONTHLY-2500",
    },
    "M2M_QUARTERLY_7500": {
        "price_usd": 7500,
        "billing_cycle": "quarterly_auto_renew",
        "included_unlocks": 350,
        "mor_checkout_url": "https://determinationdata.com/oem.html?sku=M2M_TIER_QUARTERLY_7500",
        "wire_memo": "AWX-M2M-QUARTERLY-7500",
    },
    "M2M_ANNUAL_25000": {
        "price_usd": 25000,
        "billing_cycle": "annual_enterprise_unlimited",
        "included_unlocks": 2500,
        "mor_checkout_url": "https://determinationdata.com/oem.html?sku=M2M_TIER_ANNUAL_25000",
        "wire_memo": "AWX-M2M-ANNUAL-25000",
    },
}


def normalize_corporate_identifier(raw: str) -> str:
    s = str(raw or "").strip().upper()
    if re.match(r"^(EIN|UEI|LEI|CIK|DOT|USDOT):", s):
        return s
    digits = re.sub(r"[^0-9]", "", s)
    if len(digits) == 9 and "-" in s:
        return f"EIN:{digits}"
    if len(s) == 20 and s.isalnum():
        return f"LEI:{s}"
    if len(s) == 12 and s.isalnum():
        return f"UEI:{s}"
    return s


def local_blind_probe(bloom_bytes: bytes, entity_token: str) -> Dict[str, Any]:
    """0-byte outbound local RAM blind-match against an 8,208-byte OMGBLM57 salted filter."""
    if len(bloom_bytes) < 16:
        raise ValueError("Invalid OMGBLM57 buffer")
    magic, m_bytes, k_hash, ver = struct.unpack(">8sIHH", bloom_bytes[:16])
    if magic != BLOOM_MAGIC or ver != 1 or len(bloom_bytes) != 16 + m_bytes:
        raise ValueError("Corrupt OMGBLM57 header")
    norm = normalize_corporate_identifier(entity_token)
    dig = hashlib.sha256((BLOOM_SALT + norm).encode("utf-8")).digest()
    h1, h2 = struct.unpack(">QQ", dig[:16])
    step, m_bits, body = h2 | 1, m_bytes * 8, bloom_bytes[16:]
    hit = all(body[(((h1 + i * step) & 0xFFFFFFFFFFFFFFFF) % m_bits) >> 3] & (1 << ((((h1 + i * step) & 0xFFFFFFFFFFFFFFFF) % m_bits) & 7)) for i in range(k_hash))
    blind_hash = hashlib.sha256((BLOOM_SALT + norm).encode("utf-8")).hexdigest()
    res: Dict[str, Any] = {
        "hit": bool(hit),
        "normalized_scope": norm.split(":")[0] if ":" in norm else "CORP_TOKEN",
        "blind_entity_hash": blind_hash,
        "outbound_bytes_leaked": 0,
    }
    if hit:
        res["next_m2m_action"] = {
            "protocol": "HTTP_402_METERED_UNLOCK",
            "endpoint": f"{DEFAULT_GATEWAY}/api/v1/m2m/verify",
            "header_required": "x-api-key: st_live_<PREPAID_TOKEN>",
            "prepaid_topup_tiers": M2M_PREPAID_TIERS,
        }
    return res


def unlock_statutory_evidence(
    entity_token: str,
    sku_id: str = "OMEGA_BUNDLE",
    api_key: Optional[str] = None,
    gateway_url: str = DEFAULT_GATEWAY,
) -> Dict[str, Any]:
    """Calls metered edge endpoint; returns structured HTTP-402 machine top-up manifest when unauthenticated/depleted."""
    norm = normalize_corporate_identifier(entity_token)
    eh = hashlib.sha256((BLOOM_SALT + norm).encode("utf-8")).hexdigest()
    key = api_key or os.environ.get("STRATA_M2M_API_KEY", "")
    payload = json.dumps({"sku_id": sku_id, "entity_hash": eh}).encode("utf-8")
    req = urllib.request.Request(
        f"{gateway_url.rstrip('/')}/api/v1/m2m/verify",
        data=payload,
        headers={"Content-Type": "application/json", "x-api-key": key, "User-Agent": "StrataM2MSDK/2.4.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return {"http_status": resp.status, "unlocked": True, "data": json.loads(resp.read().decode("utf-8"))}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="ignore")
        body = json.loads(raw) if raw.strip().startswith("{") else {"error": raw[:200]}
        if e.code == 402:
            body.setdefault("prepaid_topup_tiers", M2M_PREPAID_TIERS)
            body.setdefault("machine_auto_topup_supported", True)
        return {"http_status": e.code, "unlocked": False, "m2m_402_quote": body}


def cli_main() -> int:
    if len(sys.argv) < 3:
        print(json.dumps({"sdk": "determinationdata-statutory-desk", "version": "2.4.0", "tiers": M2M_PREPAID_TIERS}, indent=2))
        return 0
    bloom_p, tok = Path(sys.argv[1]), sys.argv[2]
    print(json.dumps(local_blind_probe(bloom_p.read_bytes(), tok), indent=2))
    return 0
