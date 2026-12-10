"""Zero-key client for the Determination Data public extract.

One HTTPS GET to determinationdata.com, stdlib only, no credentials, no API key.

Not a consumer report. Business-to-business use. Entity-level records only, no PII.
Data: https://determinationdata.com/sample/  -  Method: https://determinationdata.com/briefs/
"""

from __future__ import annotations

import csv
import io
import json
import urllib.request
from typing import Any, Iterable

__version__ = "0.1.1"

BASE_URL = "https://determinationdata.com"
SAMPLE_URL = f"{BASE_URL}/sample/determinationdata_sample_1000.csv"
METHOD_URL = f"{BASE_URL}/briefs/"
DISPUTE_URL = f"{BASE_URL}/dispute.html"

COLUMNS = [
    "norm_name",
    "state",
    "zip5",
    "ein_masked",
    "late_amt_usd",
    "risk_light",
    "naics2",
    "state_pct",
    "osha_search",
    "usaspending_search",
]

_CACHE: list[dict[str, Any]] | None = None


def _as_float(value: str | None) -> float:
    try:
        return float(value) if value not in (None, "") else 0.0
    except ValueError:
        return 0.0


def _normalise(row: dict[str, str]) -> dict[str, Any]:
    ein = (row.get("ein_masked") or "").strip()
    naics = (row.get("naics2") or "").strip()
    pct = (row.get("state_pct") or "").strip()
    return {
        "norm_name": row.get("norm_name", ""),
        "state": row.get("state", ""),
        "zip5": row.get("zip5", ""),
        "ein_masked": ein or None,
        "late_amt_usd": _as_float(row.get("late_amt_usd")),
        "risk_light": row.get("risk_light", ""),
        "naics2": naics or None,
        "state_pct": _as_float(pct) if pct else None,
        "osha_search": row.get("osha_search", ""),
        "usaspending_search": row.get("usaspending_search", ""),
    }


def load_sample(refresh: bool = False) -> list[dict[str, Any]]:
    """Fetch and parse the public 1,000-row extract. Cached per process."""
    global _CACHE
    if _CACHE is not None and not refresh:
        return _CACHE

    req = urllib.request.Request(
        SAMPLE_URL,
        headers={
            "Accept": "text/csv",
            "User-Agent": "determinationdata-risk-desk/0.1.1 (+https://determinationdata.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed https URL
        if resp.status != 200:
            raise RuntimeError(f"Sample fetch failed: HTTP {resp.status} from {SAMPLE_URL}")
        text = resp.read().decode("utf-8-sig", errors="replace")

    rows = [_normalise(r) for r in csv.DictReader(io.StringIO(text))]
    _CACHE = rows
    return rows


def parse_csv(text: str) -> list[dict[str, str]]:
    """Parse CSV text into dicts. Exposed for tests and for offline use."""
    return list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))


def lookup_entity(name: str, state: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    """Case-insensitive substring match on the normalised legal name."""
    query = str(name or "").strip().upper()
    if not query:
        return []
    st = str(state).strip().upper() if state else None
    rows = [
        r
        for r in load_sample()
        if query in r["norm_name"] and (st is None or r["state"] == st)
    ]
    rows.sort(key=lambda r: r["late_amt_usd"], reverse=True)
    return rows[:limit]


def entities_by_state(state: str, limit: int = 25) -> list[dict[str, Any]]:
    """All sample rows in a jurisdiction, largest outstanding balance first."""
    st = str(state or "").strip().upper()
    if len(st) != 2 or not st.isalpha():
        raise ValueError("state must be a two-letter code, e.g. NY")
    rows = [r for r in load_sample() if r["state"] == st]
    rows.sort(key=lambda r: r["late_amt_usd"], reverse=True)
    return rows[:limit]


def sample_info() -> dict[str, Any]:
    """What this extract is, and what it is not."""
    rows = load_sample()
    late = [r for r in rows if r["late_amt_usd"] > 0]
    return {
        "source": SAMPLE_URL,
        "method": METHOD_URL,
        "rows": len(rows),
        "rows_with_late_balance": len(late),
        "outstanding_late_usd_in_sample": round(sum(r["late_amt_usd"] for r in late), 2),
        "red_multi_hop_rows": sum(1 for r in rows if r["risk_light"] == "RED_MULTI_HOP"),
        "columns": COLUMNS,
        "register_size": 57013,
        "snapshot": "2026-12-09",
        "notice": (
            "This is a 1,000-row sample of a 57,013-entity register. Sample sums are not register "
            "totals. Not a consumer report; business-to-business use only."
        ),
    }


__all__: Iterable[str] = [
    "BASE_URL",
    "METHOD_URL",
    "SAMPLE_URL",
    "COLUMNS",
    "load_sample",
    "parse_csv",
    "lookup_entity",
    "entities_by_state",
    "sample_info",
]
