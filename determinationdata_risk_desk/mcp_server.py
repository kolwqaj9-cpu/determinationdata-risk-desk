"""Minimal MCP stdio server for the Determination Data public extract.

Transport: newline-delimited JSON-RPC 2.0 on stdin/stdout. Zero dependencies,
zero credentials for the read-only public tools; the two Strata Apex tools call the
hosted tollbooth over HTTPS (blind_probe needs no key, unlock needs an st_live_ token).
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from typing import Any

from . import client

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "determinationdata-risk-desk", "version": client.__version__}
APEX_BASE = "https://determinationdata.com"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "lookup_entity",
        "description": (
            "Look up U.S. organisations in the Determination Data late-remittance register by legal "
            "name. Returns outstanding Form 5500 Schedule H late participant remittance, the "
            "cross-registry risk indicator, within-state percentile, and pre-built OSHA / USAspending "
            "verification links. Covers the free 1,000-row public sample, not the full register."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Legal name or fragment, case-insensitive."},
                "state": {"type": "string", "description": "Optional two-letter state filter, e.g. NY."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "Max rows, default 20."},
            },
            "required": ["name"],
        },
    },
    {
        "name": "entities_by_state",
        "description": (
            "List the largest outstanding late-remittance filers in one U.S. jurisdiction from the "
            "public sample."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "state": {"type": "string", "description": "Two-letter state code, e.g. TX."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "Max rows, default 25."},
            },
            "required": ["state"],
        },
    },
    {
        "name": "sample_info",
        "description": (
            "Describe the dataset: row count, columns, snapshot date and compliance position of the "
            "public extract."
        ),
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "blind_probe",
        "description": (
            "Blind-screen up to 1,000 SHA-256 entity tokens (32-64 hex) against the OpenTimestamps-anchored "
            "Strata vintage book. Returns matched_total, hit counts by family, empirical and empirical-Bayes "
            "shrunk lift, the vintage Merkle root and an unlock URL. No API key required; discloses no names, "
            "case files or identifiers."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tokens": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1,
                    "maxItems": 1000,
                    "description": "SHA-256 blind entity tokens (hex).",
                }
            },
            "required": ["tokens"],
        },
    },
    {
        "name": "unlock_statutory_evidence",
        "description": (
            "Unlock redacted statutory case references, contagion hop, evidence digest and rounded exposure "
            "band for blind tokens, using a paid st_live_ API token (offline HMAC verification; each call "
            "decrements the signed quota and returns a refreshed token)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "token": {"type": "string", "description": "st_live_... API token."},
                "tokens": {
                    "type": "array",
                    "items": {"type": "string"},
                    "maxItems": 100,
                    "description": "SHA-256 blind entity tokens to unlock.",
                },
            },
            "required": ["token", "tokens"],
        },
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
        return _text({"matches": len(rows), "rows": rows, "notice": COMPLIANCE_NOTE})

    if name == "entities_by_state":
        state = args.get("state", "")
        rows = client.entities_by_state(state, int(args.get("limit", 25)))
        if not rows:
            return _text(f'No sample rows for state "{state}".')
        return _text({"state": state, "rows": len(rows), "entities": rows, "notice": COMPLIANCE_NOTE})

    if name == "sample_info":
        return _text(client.sample_info())

    if name == "blind_probe":
        return _text(_apex_post("/api/v1/blind-probe", {"tokens": args.get("tokens") or []}))

    if name == "unlock_statutory_evidence":
        tok = str(args.get("token") or "").strip()
        if not tok:
            return _text({"ok": False, "error": "an st_live_... API token is required as arguments.token"})
        return _text(_apex_post("/api/v1/unlock", {"tokens": args.get("tokens") or []},
                                {"Authorization": "Bearer " + tok}))

    raise ValueError(f"Unknown tool: {name}")


def _apex_post(path: str, payload: dict[str, Any], headers: dict[str, str] | None = None) -> Any:
    """POST JSON to the hosted Strata Apex tollbooth (stdlib only)."""
    h = {"Content-Type": "application/json", "User-Agent": "determinationdata-risk-desk/" + client.__version__}
    if headers:
        h.update(headers)
    req = urllib.request.Request(APEX_BASE + path, data=json.dumps(payload).encode("utf-8"), headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            return json.loads(exc.read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            return {"ok": False, "error": f"HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": type(exc).__name__ + ": " + str(exc)[:160]}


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
