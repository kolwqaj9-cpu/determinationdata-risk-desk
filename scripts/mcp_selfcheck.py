#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MCP introspection self-check for the determinationdata-risk-desk stdio server.

Feeds JSON-RPC `initialize` + `tools/list` into `python -m determinationdata_risk_desk` and
verifies: 7 tools, every input property carries a description, and every tool carries MCP
toolAnnotations (readOnlyHint etc.). Zero network, zero dependencies, safe to run in Docker build.

Usage: python scripts/mcp_selfcheck.py [--exe python]
"""
from __future__ import annotations

import json
import subprocess
import sys


def main() -> int:
    exe = sys.executable
    if "--exe" in sys.argv:
        exe = sys.argv[sys.argv.index("--exe") + 1]
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "mcp-selfcheck", "version": "1.0"}}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    ]
    stdin_payload = "".join(json.dumps(r) + "\n" for r in reqs)
    proc = subprocess.run(
        [exe, "-m", "determinationdata_risk_desk"],
        input=stdin_payload, capture_output=True, text=True, timeout=30,
    )
    lines = [ln for ln in (proc.stdout or "").splitlines() if ln.strip()]
    resps = {}
    for ln in lines:
        try:
            msg = json.loads(ln)
        except Exception:
            continue
        if isinstance(msg, dict) and msg.get("id") in (1, 2):
            resps[msg["id"]] = msg
    errors = []
    init = (resps.get(1) or {}).get("result") or {}
    if not (init.get("serverInfo") or {}).get("name"):
        errors.append("initialize_missing_serverInfo")
    tools = ((resps.get(2) or {}).get("result") or {}).get("tools") or []
    if len(tools) < 7:
        errors.append(f"tools_count={len(tools)}")
    for t in tools:
        name = t.get("name", "?")
        ann = t.get("annotations")
        if not isinstance(ann, dict) or "readOnlyHint" not in ann:
            errors.append(f"{name}:missing_annotations")
        props = ((t.get("inputSchema") or {}).get("properties") or {})
        for pname, pspec in props.items():
            if not isinstance(pspec, dict) or not pspec.get("description"):
                errors.append(f"{name}.{pname}:missing_description")
    out = {
        "ok": not errors,
        "server": (init.get("serverInfo") or {}).get("name", ""),
        "version": (init.get("serverInfo") or {}).get("version", ""),
        "tools": [t.get("name") for t in tools],
        "tool_count": len(tools),
        "annotations_present": sum(1 for t in tools if isinstance(t.get("annotations"), dict)),
        "errors": errors,
    }
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
