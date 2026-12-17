"""Zero-key client for the Determination Data public extract.

One HTTPS GET to determinationdata.com, stdlib only, no credentials, no API key.

Not a consumer report. Business-to-business use. Entity-level records only, no PII.
Data: https://determinationdata.com/sample/  -  Method: https://determinationdata.com/briefs/
"""

from __future__ import annotations

import csv
import io
import json
import time
import urllib.error
import urllib.request
from typing import Any, Iterable

__version__ = "0.6.2"

BASE_URL = "https://determinationdata.com"
SAMPLE_URL = f"{BASE_URL}/sample/determinationdata_sample_1000.csv"
METHOD_URL = f"{BASE_URL}/briefs/"
DISPUTE_URL = f"{BASE_URL}/dispute.html"
OPENAPI_URL = f"{BASE_URL}/openapi.json"
MCP_CONFIG_URL = f"{BASE_URL}/.well-known/mcp.json"
PIT_SAMPLE_URL = f"{BASE_URL}/samples/strata_pit_panel_sample.parquet"
BLIND_PROBE_URL = f"{BASE_URL}/api/v1/blind-probe"
UNLOCK_URL = f"{BASE_URL}/api/v1/unlock"
SELF_SERVE_URL = f"{BASE_URL}/api/v1/self-serve-order"
OEM_TRIAL_URL = f"{BASE_URL}/oem.html#trial"

# Wave-9: 主站 + desk 双活远程 MCP 端点（按序故障切换）
MCP_ENDPOINTS = [
    f"{BASE_URL}/api/mcp",
    "https://desk.determinationdata.com/api/mcp",
]
MCP_STANDBY_NOTE = "Primary determinationdata.com/api/mcp; hot standby desk.determinationdata.com/api/mcp (same server, same tools)."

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
            "User-Agent": "determinationdata-risk-desk/" + __version__ + " (+https://determinationdata.com)",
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


def remote_mcp_ping(timeout: float = 12.0) -> dict[str, Any]:
    """Failover probe: POST JSON-RPC initialize to each MCP endpoint in order.

    Returns {"ok": bool, "endpoint": str, "server": str, "version": str, "tried": [{"endpoint","status","ok"}]}.
    Stdlib only; no key required (sandbox limits apply per IP/day).
    """
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                                  "clientInfo": {"name": "determinationdata-risk-desk", "version": __version__}}}).encode()
    tried = []
    for ep in MCP_ENDPOINTS:
        try:
            req = urllib.request.Request(ep, data=body, method="POST",
                                         headers={"Content-Type": "application/json",
                                                  "Accept": "application/json, text/event-stream",
                                                  "User-Agent": "determinationdata-risk-desk/" + __version__})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", "replace")
                txt = raw
                for line in raw.splitlines():
                    if line.startswith("data:"):
                        txt = line[5:].strip(); break
                j = json.loads(txt)
                si = (j.get("result") or {}).get("serverInfo") or {}
                tried.append({"endpoint": ep, "status": r.status, "ok": bool(si)})
                if si:
                    return {"ok": True, "endpoint": ep, "server": si.get("name", ""), "version": si.get("version", ""), "tried": tried}
        except Exception as e:
            tried.append({"endpoint": ep, "status": 0, "ok": False, "error": type(e).__name__})
    return {"ok": False, "endpoint": "", "server": "", "version": "", "tried": tried}



# ---- V2.0 surfaces (SDK 0.6.2): OpenAPI / MCP manifest / idempotent unlock / corporate trial / PIT Parquet ----

def _http_json(url: str, payload: dict | None = None, headers: dict | None = None,
               retries: int = 2, backoff: float = 0.6, timeout: float = 45.0) -> Any:
    """JSON GET/POST helper (stdlib only). POST retries on transport errors, HTTP 5xx and 429.

    Retries re-send the identical payload and bearer token, so the tollbooth's idempotent
    ledger (keyed by token_fp + blind_uid_sha256) never double-charges.
    """
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    h = {"User-Agent": "determinationdata-risk-desk/" + __version__, "Accept": "application/json"}
    if body is not None:
        h["Content-Type"] = "application/json"
    if headers:
        h.update(headers)
    last: Any = {"ok": False, "error": "request_not_sent"}
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=body, headers=h, method=("GET" if body is None else "POST"))
        retryable = False
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            try:
                last = json.loads(exc.read().decode("utf-8"))
            except Exception:  # noqa: BLE001
                last = {"ok": False, "error": f"HTTP {exc.code}"}
            retryable = exc.code >= 500 or exc.code == 429
        except Exception as exc:  # noqa: BLE001
            last = {"ok": False, "error": type(exc).__name__ + ": " + str(exc)[:160]}
            retryable = True
        if not retryable or attempt >= retries:
            break
        time.sleep(backoff * (attempt + 1))
    return last


def get_openapi() -> dict[str, Any]:
    """Fetch the live OpenAPI 3.1.0 description (14 paths) of the Determination Data tollbooth."""
    return _http_json(OPENAPI_URL, retries=1)


def get_mcp_config() -> dict[str, Any]:
    """Fetch the live /.well-known/mcp.json manifest (streamable-http endpoint + tool list)."""
    return _http_json(MCP_CONFIG_URL, retries=1)


def blind_probe(tokens: list[str], ref: str = "sdk_python") -> dict[str, Any]:
    """Blind-screen SHA-256 entity tokens (32-64 hex). No key required; discloses counts only."""
    return _http_json(BLIND_PROBE_URL, {"tokens": list(tokens)}, {"X-Strata-Ref": ref}, retries=2)


def unlock_evidence(token: str, tokens: list[str], ref: str = "sdk_python", retries: int = 3) -> dict[str, Any]:
    """Unlock redacted statutory references with a paid st_live_ token. Billing is idempotent.

    A retried call with the identical bearer token and token list returns quota_charged=0 and
    idempotent_replays>=1. Pass the returned ``token_refresh`` as the token of the next call.
    """
    res = _http_json(UNLOCK_URL, {"tokens": list(tokens)},
                     {"Authorization": "Bearer " + str(token).strip(), "X-Strata-Ref": ref}, retries=retries)
    if isinstance(res, dict) and res.get("ok") is True:
        res.setdefault(
            "sdk_note",
            "Idempotent billing: re-sending the same token + tokens returns quota_charged=0 and "
            "idempotent_replays>=1 without charging again; quota_remaining is authoritative.",
        )
    return res


def apply_corporate_trial(email: str, company: str = "", tier: str = "API_PACK",
                          ref: str = "sdk_python") -> dict[str, Any]:
    """Apply for the self-serve corporate trial (3 unlock units, work e-mail domains only).

    One trial per registrable corporate domain per 30 days; public/disposable mailboxes receive a
    consultation receipt only. The response carries the st_live_ trial token, order_id, signed
    proforma invoice URL and quota. The call is idempotent for the same (email, tier, company):
    a replay returns the same order_id, token and invoice with email.sent=false.
    """
    return _http_json(SELF_SERVE_URL, {"email": str(email).strip(), "company": str(company or ""),
                                       "tier": str(tier or "API_PACK"), "ref": ref},
                      {"X-Strata-Ref": ref}, retries=2)


PIT_EXAMPLE_SQL = (
    "SELECT parent_ticker, parent_name, as_of_date, units_active_18m, acute_90d_events, "
    "active_18m_events, TRY_CAST(exp_active_18m_usd AS DOUBLE) AS exp_active_18m_usd, "
    "max_record_public_date FROM read_parquet('{parquet}') "
    "WHERE panel_scope = 'LATEST_MONTH_ALL_PARENTS' "
    "ORDER BY TRY_CAST(exp_active_18m_usd AS DOUBLE) DESC LIMIT {limit}"
)


def pit_panel_info() -> dict[str, Any]:
    """Describe the remote 5-year point-in-time panel Parquet and the DuckDB query example."""
    return {
        "parquet_url": PIT_SAMPLE_URL,
        "rows": 2697,
        "parents": 237,
        "months": 60,
        "panel_scope_values": ["TOP40_PARENTS_BY_LATEST_ACTIVE_EXPOSURE", "LATEST_MONTH_ALL_PARENTS",
                               "ALL_LISTED_PARENTS_AGGREGATE"],
        "columns": ["as_of_date", "month", "parent_cik", "parent_ticker", "parent_name", "n_entities",
                    "units_active_18m", "new_events_month", "acute_90d_events", "active_18m_events",
                    "exp_active_18m_usd", "max_record_public_date", "panel_scope"],
        "example_sql": PIT_EXAMPLE_SQL,
        "duckdb_snippet": (
            "INSTALL httpfs; LOAD httpfs;\n"
            "SELECT * FROM read_parquet('" + PIT_SAMPLE_URL + "') LIMIT 20;"
        ),
        "note": ("Strict point-in-time panel (INV_5: 14,220 parent-month rows checked, 0 look-ahead "
                 "violations). Sample exposes 40 top parents x 60 months + latest month for all 237 parents."),
    }


def pit_panel_query(sql: str | None = None, parquet_url: str = PIT_SAMPLE_URL,
                    limit: int = 20) -> list[dict[str, Any]]:
    """Run a DuckDB query directly against the remote PIT Parquet (optional dependency: duckdb).

    ``sql`` may use the placeholders ``{parquet}`` and ``{limit}``; when omitted the curated
    PIT_EXAMPLE_SQL is executed. Requires ``pip install duckdb`` (or ``pip install
    'determinationdata-risk-desk[pit]'``).
    """
    try:
        import duckdb  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("duckdb is required for pit_panel_query(): pip install duckdb") from exc
    con = duckdb.connect()
    try:
        try:
            con.execute("INSTALL httpfs; LOAD httpfs;")
        except Exception:  # noqa: BLE001 - already bundled in recent duckdb builds
            pass
        q = (sql or PIT_EXAMPLE_SQL).replace("{parquet}", parquet_url).replace("{limit}", str(int(limit)))
        cur = con.execute(q)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]
    finally:
        con.close()


__all__: Iterable[str] = [
    "BASE_URL",
    "MCP_ENDPOINTS",
    "remote_mcp_ping",
    "METHOD_URL",
    "SAMPLE_URL",
    "COLUMNS",
    "OPENAPI_URL",
    "MCP_CONFIG_URL",
    "PIT_SAMPLE_URL",
    "BLIND_PROBE_URL",
    "UNLOCK_URL",
    "SELF_SERVE_URL",
    "OEM_TRIAL_URL",
    "get_openapi",
    "get_mcp_config",
    "blind_probe",
    "unlock_evidence",
    "apply_corporate_trial",
    "PIT_EXAMPLE_SQL",
    "pit_panel_info",
    "pit_panel_query",
    "load_sample",
    "parse_csv",
    "lookup_entity",
    "entities_by_state",
    "sample_info",
]
