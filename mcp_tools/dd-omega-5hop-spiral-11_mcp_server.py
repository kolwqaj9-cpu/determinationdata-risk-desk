#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standard stdio MCP JSON-RPC tool server for DD-OMEGA-5HOP-SPIRAL-11.
Serves real queries against the bundled 100-row public verification sample (sample_100.parquet).
Full institutional entity dataset & commercial licence: https://determinationdata.com/checkout/mor?sku=DD-OMEGA-5HOP-SPIRAL-11
Written desk (no calls): records@determinationdata.com
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import duckdb

HERE = Path(__file__).resolve().parent
SAMPLE_PQ = HERE / "sample_100.parquet"
SKU_ID = "DD-OMEGA-5HOP-SPIRAL-11"
CHECKOUT_URL = "https://determinationdata.com/checkout/mor?sku=DD-OMEGA-5HOP-SPIRAL-11"
ENT_COL = "entity_name"
SCORE_COL = "death_spiral_5hop_idx"
TITLE = "UK 4-Hop Grid Queue x EA x Companies House x PSC Beneficial Owners"


def query_entities(keyword: str = "", min_score: float = 0.0, limit: int = 10) -> List[Dict[str, Any]]:
    if not SAMPLE_PQ.exists():
        return []
    con = duckdb.connect(":memory:")
    lim = max(1, min(50, int(limit)))
    kw = (keyword or "").replace("'", "''").strip().upper()
    where = [f"TRY_CAST(\"{SCORE_COL}\" AS DOUBLE) >= {float(min_score)}"]
    if kw:
        where.append(f"UPPER(CAST(\"{ENT_COL}\" AS VARCHAR)) LIKE '%{kw}%'")
    sql = f"SELECT * FROM read_parquet('{SAMPLE_PQ.as_posix()}') WHERE {' AND '.join(where)} ORDER BY TRY_CAST(\"{SCORE_COL}\" AS DOUBLE) DESC LIMIT {lim}"
    df = con.execute(sql).df()
    con.close()
    return df.fillna("").to_dict(orient="records")


def get_dataset_summary() -> Dict[str, Any]:
    con = duckdb.connect(":memory:")
    n, sd, mx = con.execute(
        f"SELECT COUNT(*), COALESCE(STDDEV(TRY_CAST(\"{SCORE_COL}\" AS DOUBLE)), 0.0), "
        f"COALESCE(MAX(TRY_CAST(\"{SCORE_COL}\" AS DOUBLE)), 0.0) FROM read_parquet('{SAMPLE_PQ.as_posix()}')"
    ).fetchone()
    con.close()
    return {"sku": SKU_ID, "title": TITLE, "sample_rows": int(n), "score_stddev": round(float(sd), 4), "score_max": round(float(mx), 4), "checkout_url": CHECKOUT_URL}


def handle_rpc(msg: Dict[str, Any]) -> Dict[str, Any]:
    mid = msg.get("id")
    method = str(msg.get("method") or "")
    params = msg.get("params") or {}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": "2024-11-05", "serverInfo": {"name": f"strata-{SKU_ID.lower()}", "version": "2.0.0"}, "capabilities": {"tools": {}}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": "query_entities", "description": f"Query {SKU_ID} 100-row sample by entity keyword or min score.", "inputSchema": {"type": "object", "properties": {"keyword": {"type": "string"}, "min_score": {"type": "number"}, "limit": {"type": "integer"}}}},
            {"name": "get_dataset_summary", "description": f"Return summary stats & commercial checkout link for {SKU_ID}.", "inputSchema": {"type": "object", "properties": {}}},
        ]}}
    if method == "tools/call":
        tname = params.get("name")
        args = params.get("arguments") or {}
        if tname == "get_dataset_summary":
            data = get_dataset_summary()
        else:
            data = {"sku": SKU_ID, "checkout_url": CHECKOUT_URL, "records": query_entities(args.get("keyword", ""), float(args.get("min_score") or 0.0), int(args.get("limit") or 10))}
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, default=str)}]}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        r1 = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        r2 = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "get_dataset_summary", "arguments": {}}})
        r3 = handle_rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "query_entities", "arguments": {"limit": 3}}})
        print(json.dumps({"self_test": "PASS", "sku": SKU_ID, "tools_count": len(r1["result"]["tools"]), "summary": json.loads(r2["result"]["content"][0]["text"]), "sample_top3_count": len(json.loads(r3["result"]["content"][0]["text"])["records"])}, ensure_ascii=False))
        return 0
    for line in sys.stdin:
        s = line.strip()
        if not s:
            continue
        try:
            resp = handle_rpc(json.loads(s))
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)[:120]}}) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
