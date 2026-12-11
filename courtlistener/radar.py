#!/usr/bin/env python3
"""radar.py — CourtListener sweep for OSHA / employment / procurement opinions.

CourtListener's REST API is credentialed. Verified on 2026-12-11:
  GET /api/rest/v4/search/?q=...            -> 401 {"detail":"Authentication credentials were not provided."}
  GET /api/rest/v3/search/?q=...            -> 403 {"detail":"Anonymous users don't have permission ..."}
So this tool refuses to pretend. It requires COURTLISTENER_API_TOKEN and exits 2 with a
plain explanation when the token is absent. Create a free account token at
https://www.courtlistener.com/profile/api-token/ — no card, no approval queue.

Why a court radar next to a filing register: a Form 5500 lapse is a leading indicator of a
sponsor in trouble; an appellate opinion naming the sponsor is the lagging confirmation of
the same trouble. Watching both is how a vendor file stops being a snapshot.

Usage
  python radar.py --check                     # auth + one query, prints what came back
  python radar.py --query '"Occupational Safety" AND "willful"' --court ca9 --days 365
  python radar.py --query 'ERISA AND "fiduciary"' --out radar.jsonl --limit 40

Exit codes: 0 ok · 2 missing token · 3 HTTP error · 4 empty result.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

API = "https://www.courtlistener.com/api/rest/v4/search/"
UA = "ddr-courtlistener-radar/1.0 (+https://determinationdata.com)"


def token() -> str:
    t = os.environ.get("COURTLISTENER_API_TOKEN", "").strip()
    if not t:
        print(
            "COURTLISTENER_API_TOKEN is not set.\n"
            "The CourtListener REST API rejects anonymous callers (v4 -> 401, v3 -> 403,\n"
            "verified 2026-12-11). Get a free token at\n"
            "  https://www.courtlistener.com/profile/api-token/\n"
            "then: export COURTLISTENER_API_TOKEN=<token>",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return t


def search(q: str, court: str, days: int, limit: int, tok: str) -> list[dict]:
    filed_after = (date.today() - timedelta(days=days)).isoformat()
    params = {
        "q": q,
        "type": "o",
        "order_by": "dateFiled desc",
        "filed_after": filed_after,
    }
    if court:
        params["court"] = court
    out: list[dict] = []
    url = API + "?" + urllib.parse.urlencode(params)
    while url and len(out) < limit:
        req = urllib.request.Request(
            url, headers={"Authorization": f"Token {tok}", "user-agent": UA})
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = json.loads(resp.read().decode())
        for row in data.get("results", []):
            out.append({
                "case": row.get("caseName") or row.get("case_name"),
                "court": row.get("court") or row.get("court_id"),
                "date_filed": row.get("dateFiled") or row.get("date_filed"),
                "citation": row.get("citation"),
                "docket": row.get("docketNumber") or row.get("docket_number"),
                "url": "https://www.courtlistener.com" + (row.get("absolute_url") or ""),
                "snippet": (row.get("text") or "")[:400],
            })
            if len(out) >= limit:
                break
        url = data.get("next")
        time.sleep(1.0)          # be polite; the API is donated infrastructure
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default='"Occupational Safety" AND "willful"')
    ap.add_argument("--court", default="")
    ap.add_argument("--days", type=int, default=365)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--out", default="")
    ap.add_argument("--check", action="store_true", help="auth + one-row probe only")
    args = ap.parse_args()

    tok = token()
    try:
        rows = search(args.query, args.court, args.days, 1 if args.check else args.limit, tok)
    except urllib.error.HTTPError as exc:
        print(f"[http] {exc.code} {exc.reason}", file=sys.stderr)
        return 3
    except urllib.error.URLError as exc:
        print(f"[http] {exc.reason}", file=sys.stderr)
        return 3

    if not rows:
        print("[empty] 200 but zero results — widen the window or drop the court filter")
        return 4
    if args.check:
        print(json.dumps({"auth": "ok", "first": rows[0]}, indent=1, ensure_ascii=False))
        return 0

    body = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    if args.out:
        Path(args.out).write_text(body + "\n", encoding="utf-8")
        print(json.dumps({"rows": len(rows), "out": args.out}, indent=1))
    else:
        print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
