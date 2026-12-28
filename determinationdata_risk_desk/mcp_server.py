"""Minimal MCP stdio server for the Determination Data public extract.

Transport: newline-delimited JSON-RPC 2.0 on stdin/stdout. Zero dependencies,
zero credentials for the read-only public tools; the Strata Apex tools call the hosted
tollbooth over HTTPS (blind_probe needs no key, unlock needs an st_live_ token, corporate trial
needs only a work e-mail, and pit_panel_sample returns the remote DuckDB PIT Parquet recipe).
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from typing import Any

from . import client, free_metadata

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "determinationdata-risk-desk", "version": client.__version__}
APEX_BASE = "https://determinationdata.com"

_FREE_META_DESC = (
    "Free-tier statutory public metadata returned on any hit: jurisdiction(s), risk/violation "
    "category, statutory record year range and 10 real non-natural-person plaintext example rows. "
    "Multi-hop controller penetration, same-address shell clustering and the full offline "
    "DuckDB/XLSX dossier remain locked in the paid tier."
)

TOOLS: list[dict[str, Any]] = [
    {
        "name": "lookup_entity",
        "title": "Entity lookup (public sample)",
        "description": (
            "Look up U.S. organisations in the Determination Data late-remittance register by legal "
            "name. Returns outstanding Form 5500 Schedule H late participant remittance, the "
            "cross-registry risk indicator, within-state percentile, pre-built OSHA / USAspending "
            "verification links, and free-tier statutory public metadata (jurisdiction, risk "
            "category, record year range, 10 plaintext non-natural-person examples). Covers the "
            "free 1,000-row public sample, not the full register."
        ),
        "annotations": {
            "title": "Entity lookup (public sample)",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Legal name or fragment to match, case-insensitive substring against normalised organisation names, e.g. 'COLBY'."},
                "state": {"type": "string", "description": "Optional two-letter U.S. state filter, e.g. NY; omit to search all jurisdictions."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "Maximum rows to return, sorted by outstanding late remittance descending. Default 20, max 50."},
            },
            "required": ["name"],
        },
    },
    {
        "name": "entities_by_state",
        "title": "Largest late-remittance filers by state",
        "description": (
            "List the largest outstanding late-remittance filers in one U.S. jurisdiction from the "
            "public sample, with free-tier statutory public metadata (jurisdiction, risk category, "
            "record year range, 10 plaintext non-natural-person examples)."
        ),
        "annotations": {
            "title": "Largest late-remittance filers by state",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "state": {"type": "string", "minLength": 2, "maxLength": 2, "description": "Two-letter U.S. state or territory code, e.g. TX or CA."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "Maximum rows to return, largest outstanding balance first. Default 25, max 50."},
            },
            "required": ["state"],
        },
    },
    {
        "name": "sample_info",
        "title": "Public sample metadata",
        "description": (
            "Describe the dataset: row count, columns, snapshot date and compliance position of the "
            "public extract, plus the free-tier metadata fields available on hits."
        ),
        "annotations": {
            "title": "Public sample metadata",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {"type": "object", "properties": {} },
    },
    {
        "name": "blind_probe",
        "title": "Blind probe (hash-only screening)",
        "description": (
            "Blind-screen up to 1,000 SHA-256 entity tokens (32-64 hex) against the OpenTimestamps "
            "Bitcoin-attested Strata vintage book. Returns matched_total, hit counts by family, empirical and "
            "empirical-Bayes shrunk lift, the vintage Merkle root, lock date and an unlock URL. On any "
            f"hit it also returns free-tier statutory public metadata: {_FREE_META_DESC} No API key required."
        ),
        "annotations": {
            "title": "Blind probe (hash-only screening)",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "tokens": {
                    "type": "array",
                    "items": {"type": "string", "pattern": "^[0-9a-fA-F]{32,64}$", "description": "One SHA-256 hex entity token (32-64 hex characters, lowercase or uppercase)."},
                    "minItems": 1,
                    "maxItems": 1000,
                    "description": "Array of 1-1,000 SHA-256 blind entity tokens (hex). Tokens are hashed identifiers; plaintext entity names are never uploaded.",
                }
            },
            "required": ["tokens"],
        },
    },
    {
        "name": "unlock_statutory_evidence",
        "title": "Unlock paid statutory evidence",
        "description": (
            "Paid tier: unlock redacted statutory case references, multi-hop contagion chain, same-address "
            "shell clustering, evidence digest, rounded measured-exposure band, vintage Merkle reference and "
            "full offline DuckDB/XLSX dossier slices for up to 100 blind tokens, using a paid st_live_ API token. "
            "Response carries quota_charged, idempotent_replays, billing_fingerprint_sha256_12, ledger mode, "
            "quota_remaining, token_refresh and per-unit evidence fields. Billing is idempotent per "
            "(token, blind_uid_sha256): transport/5xx retries are safe and never double-charge. Pass token_refresh "
            "as the token of the next call."
        ),
        "annotations": {
            "title": "Unlock paid statutory evidence",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "token": {"type": "string", "description": "Paid st_live_ API token (bearer credential). Required; never logged or echoed back."},
                "tokens": {
                    "type": "array",
                    "items": {"type": "string", "pattern": "^[0-9a-fA-F]{32,64}$", "description": "One SHA-256 hex blind entity token to unlock."},
                    "minItems": 1,
                    "maxItems": 100,
                    "description": "Array of 1-100 SHA-256 blind entity tokens to unlock; billing is per unique (token, blind entity) pair and idempotent on retry.",
                },
            },
            "required": ["token", "tokens"],
        },
    },
    {
        "name": "apply_corporate_trial",
        "title": "Apply for corporate trial",
        "description": (
            "Apply for the self-serve corporate trial: 3 unlock units (st_live_ token, 14 days) plus a signed "
            "proforma invoice, for corporate / fund / law-firm work e-mail domains only (one trial per "
            "registrable domain per 30 days; public mailboxes receive a consultation receipt). Fully "
            "asynchronous; no call is scheduled. Idempotent for the same email + company + tier."
        ),
        "annotations": {
            "title": "Apply for corporate trial",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "format": "email", "description": "Work e-mail address on a corporate domain (public mailboxes get a consultation receipt only)."},
                "company": {"type": "string", "description": "Organisation name (optional); used together with email and tier for idempotency."},
                "tier": {"type": "string", "enum": ["API_PACK", "QUANT_TICKER_FEED", "OEM_ANNUAL", "CAPEX_INTENT_FEED"], "description": "Tier of interest: API_PACK (default), QUANT_TICKER_FEED, OEM_ANNUAL or CAPEX_INTENT_FEED."},
                "ref": {"type": "string", "description": "Optional attribution ref code, e.g. sdk_python or sdk_mcp."},
            },
            "required": ["email"],
        },
    },
    {
        "name": "pit_panel_sample",
        "title": "PIT panel Parquet sample",
        "description": (
            "Describe the public 5-year point-in-time (PIT) panel Parquet sample: HTTPS URL, 13 columns, "
            "2,697 rows (40 top parents x 60 months + latest month for all 237 listed parents), and the "
            "ready-to-run remote DuckDB query example."
        ),
        "annotations": {
            "title": "PIT panel Parquet sample",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {"type": "object", "properties": {} },
    },
]

COMPLIANCE_NOTE = (
    "Source: Determination Data (Strata Data LLC), public sample tier. Not a consumer report; "
    "business-to-business use only; no FCRA-regulated data; entity-level records, no PII. "
    f"Sample: {client.SAMPLE_URL} - Method: {client.METHOD_URL}"
)


def _text(payload: Any) -> dict[str, Any]:
    body = payload if isinstance(payload, str) else json.dumps(payload, indent=2, ensure_ascii=False)
    return {"content": [{"type": "text", "text": body}]}


def call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "lookup_entity":
        rows = client.lookup_entity(args.get("name", ""), args.get("state"), int(args.get("limit", 20)))
        if not rows:
            return _text(
                f'No match for "{args.get("name", "")}" in the 1,000-row public sample. The sample '
                "is drawn by a stable hash, so absence here does not mean absence from the "
                f"57,013-entity register. Check the full sample at {client.SAMPLE_URL}."
            )
        return _text({
            "matches": len(rows),
            "hit_count": len(rows),
            "free_statutory_metadata": free_metadata.summarize_free_metadata(len(rows), rows),
            "rows": rows,
            "notice": COMPLIANCE_NOTE,
        })

    if name == "entities_by_state":
        state = args.get("state", "")
        rows = client.entities_by_state(state, int(args.get("limit", 25)))
        if not rows:
            return _text(f'No sample rows for state "{state}".')
        return _text({
            "state": state,
            "rows": len(rows),
            "hit_count": len(rows),
            "free_statutory_metadata": free_metadata.summarize_free_metadata(len(rows), rows),
            "entities": rows,
            "notice": COMPLIANCE_NOTE,
        })

    if name == "sample_info":
        info = client.sample_info()
        if isinstance(info, dict):
            info["free_tier_metadata_fields"] = [
                "hit_count", "jurisdictions", "risk_categories", "statutory_record_year_range",
                "examples_plaintext (10 real non-natural-person rows)", "locked_paid_layer",
            ]
        return _text(info)

    if name == "blind_probe":
        res = _apex_post("/api/v1/blind-probe", {"tokens": args.get("tokens") or []})
        if isinstance(res, dict):
            hit_n = 0
            for k in ("matched_total", "hits", "hit_count", "matched"):
                try:
                    if res.get(k) is not None:
                        hit_n = int(res.get(k))
                        break
                except (TypeError, ValueError):
                    continue
            if hit_n > 0:
                # awesome-osint resubmission: free tier now returns baseline statutory public metadata
                # (jurisdiction, risk category, record years, 10 plaintext non-natural-person examples)
                # alongside HIT counts; controller penetration / shell clustering / DuckDB dossier stay paid.
                res["free_statutory_metadata"] = free_metadata.summarize_free_metadata(hit_n)
            else:
                res["free_statutory_metadata"] = {
                    "hit_count": 0,
                    "note": "No hit: baseline statutory public metadata is shown only when matched_total > 0.",
                }
        return _text(res)

    if name == "unlock_statutory_evidence":
        tok = str(args.get("token") or "").strip()
        if not tok:
            return _text({"ok": False, "error": "an st_live_... API token is required as arguments.token"})
        # Retries reuse the exact same bearer token + tokens list, so the server-side idempotency
        # fingerprint (token_fp, blind_uid) guarantees a retried request is never charged twice.
        res = _apex_post("/api/v1/unlock", {"tokens": args.get("tokens") or []},
                         {"Authorization": "Bearer " + tok}, retries=3)
        if isinstance(res, dict) and res.get("ok") is True:
            res["sdk_note"] = (
                "Idempotent billing: re-sending the same token + tokens returns quota_charged=0 and "
                "idempotent_replays>=1 without charging again. quota_remaining is authoritative; when "
                "token_refresh is non-null, use it as the token for the next unlock call."
            )
        return _text(res)

    if name == "apply_corporate_trial":
        res = client.apply_corporate_trial(str(args.get("email") or ""), str(args.get("company") or ""),
                                           str(args.get("tier") or "API_PACK"), str(args.get("ref") or "sdk_mcp"))
        return _text(res)

    if name == "pit_panel_sample":
        return _text(client.pit_panel_info())

    raise ValueError(f"Unknown tool: {name}")


def _apex_post(path: str, payload: dict[str, Any], headers: dict[str, str] | None = None,
               retries: int = 2, backoff: float = 0.6) -> Any:
    """POST JSON to the hosted Strata Apex tollbooth (stdlib only).

    Retries on transport errors and HTTP 5xx (and 429) with linear backoff, re-sending the identical
    payload and bearer token. The tollbooth bills per (token_fp, blind_uid) pair in D1, so a retried
    unlock after a lost response is idempotent and never double-charges.
    """
    body = json.dumps(payload).encode("utf-8")
    h = {"Content-Type": "application/json", "User-Agent": "determinationdata-risk-desk/" + client.__version__,
         "X-Strata-Ref": "sdk_mcp"}
    if headers:
        h.update(headers)
    last: Any = {"ok": False, "error": "request_not_sent"}
    for attempt in range(retries + 1):
        req = urllib.request.Request(APEX_BASE + path, data=body, headers=h, method="POST")
        retryable = False
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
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


def handle(req: dict[str, Any]) -> dict[str, Any] | None:
    rid = req.get("id")
    is_notification = rid is None
    method = req.get("method")
    params = req.get("params") or {}

    try:
        if method == "initialize":
            return {
                "protocolVersion": params.get("protocolVersion") or PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
            }
        if method in ("notifications/initialized", "notifications/cancelled"):
            return None
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": TOOLS}
        if method == "tools/call":
            return call_tool(params.get("name", ""), params.get("arguments") or {})
        if is_notification:
            return None
        return {"__error": {"code": -32601, "message": f"Method not found: {method}"}}
    except Exception as exc:  # noqa: BLE001 - surfaced to the client as a JSON-RPC error
        if is_notification:
            return None
        return {"__error": {"code": -32603, "message": str(exc)}}


def _send(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


_CLI_ENTRY = (
    "--export-cfo-link", "--fy26-1099-close", "--ein", "--in", "--in-column",
    "--ein-column", "--out-dir", "--post", "--json", "--version", "-h", "--help",
    "--trial-apply", "--email", "--company", "--tier", "--ref", "--pit-sample", "--mcp-ping",
)


def main() -> None:
    """No arguments -> MCP stdio server, which is what an MCP client launches.

    Any recognised CLI verb or flag -> the command-line surface. One installed
    console script therefore serves both audiences:

        risk-desk                                  # MCP stdio
        risk-desk --export-cfo-link --ein 12-3456789
        python -m determinationdata_risk_desk --fy26-1099-close --in vendors.csv
    """
    argv = sys.argv[1:]
    if argv and (argv[0].startswith("-") or argv[0] in _CLI_ENTRY):
        from . import cli

        raise SystemExit(cli.main(argv))
    sys.stderr.write("determinationdata-risk-desk MCP server ready on stdio\n")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            _send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        out = handle(req)
        if out is None or req.get("id") is None:
            continue
        if "__error" in out:
            _send({"jsonrpc": "2.0", "id": req["id"], "error": out["__error"]})
        else:
            _send({"jsonrpc": "2.0", "id": req["id"], "result": out})


if __name__ == "__main__":
    main()
