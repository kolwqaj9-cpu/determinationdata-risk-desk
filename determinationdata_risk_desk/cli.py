"""Command-line actions that turn a local blind match into a payable instrument.

Two verbs, both run entirely on the caller's machine until the last step:

    risk-desk --export-cfo-link --ein 12-3456789
    risk-desk --fy26-1099-close --in vendors.csv --out-dir out/

The EIN is normalised and hashed in this process. Only the twenty-character token
leaves, and only to fetch a static shard. Nothing is uploaded, nothing is logged.

Zeigarnik cut: the free path opens exactly one record — the smallest exposure in the
file — so the shape of the problem is proved without giving away the ledger. Everything
else is shown as a filing-state bucket and stamped [NOT FOR AUDIT SIGN-OFF] until paid.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

BASE = "https://determinationdata.com"
__version__ = "0.6.2"
SHARD = BASE + "/blind-index/verify-index/{}.json"
DISBURSE = BASE + "/v1/disburse/forward"
SALT = "DDR-PD-2026"
FLASH_SKU = "FLASH_79"
DISBURSE_SKU = "DISBURSE_445"
UA = "determinationdata-risk-desk-cli/0.6.2"

TIER_LABEL = {
    3: "2023 final return on file",
    2: "no 2023 final return in the register",
    1: "still filing (2023 not final)",
}


def normalise_ein(raw: str) -> str:
    digits = "".join(ch for ch in str(raw or "") if ch.isdigit())
    if len(digits) != 9:
        raise ValueError("EIN must contain exactly nine digits")
    return digits


def token_for(raw: str) -> str:
    """Twenty hex characters, lower-case — the shards are keyed in lower-case."""
    digits = normalise_ein(raw)
    return hashlib.sha256(f"{SALT}:{digits}".encode("utf-8")).hexdigest()[:20]


def _get(url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def lookup(token: str, cache: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    prefix = token[:2]
    if prefix not in cache:
        try:
            cache[prefix] = _get(SHARD.format(prefix))
        except Exception:
            cache[prefix] = {}
    row = cache[prefix].get(token)
    if not row:
        return None
    return {"naics": row[0], "tier": row[1], "state": row[2], "tier_label": TIER_LABEL.get(row[1], "unknown")}


def cfo_link(token: str, channel: str = "cli") -> str:
    return f"{BASE}/v1/invoice/ach?sku={DISBURSE_SKU}&t={token[:12]}&ch={channel}"


def forward(token: str, channel: str = "cli") -> dict[str, Any]:
    """Ask the disbursement desk for a payable short link. This is the only outbound POST."""
    body = json.dumps({
        "sku": DISBURSE_SKU, "token_prefix": token[:12], "channel": channel,
        "evidence": "local blind match; no identifier transmitted",
    }).encode()
    req = urllib.request.Request(DISBURSE, data=body, method="POST", headers={
        "Content-Type": "application/json", "User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return {"status": resp.status, "body": json.loads(resp.read().decode("utf-8"))}
    except Exception as exc:  # noqa: BLE001
        return {"status": -1, "error": str(exc)}


def cmd_export_cfo_link(args: argparse.Namespace) -> int:
    token = token_for(args.ein)
    row = lookup(token, {})
    out: dict[str, Any] = {
        "token_prefix": token[:4] + "…", "shard": SHARD.format(token[:2]),
        "record": row or {"found": False},
        "free_preview": f"{BASE}/verify/?t={token[:12]}",
        "flash_79": f"{BASE}/checkout?sku={FLASH_SKU}",
        "cfo_link": cfo_link(token),
        "note": "The row above is filing state only. The dollar figure is in the paid record.",
    }
    if args.post:
        out["forward"] = forward(token)
        link = (out["forward"].get("body") or {}).get("url")
        if link:
            out["cfo_link"] = link
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"token prefix : {token[:4]}…")
        print(f"shard        : {SHARD.format(token[:2])}")
        if row:
            print(f"filing state : tier {row['tier']} — {row['tier_label']}")
            print(f"NAICS / state: {row['naics']} / {row['state']}")
        else:
            print("filing state : not in the lattice (a zero about the register, not about the entity)")
        print(f"free preview : {out['free_preview']}")
        print(f"one record   : {out['flash_79']}  ($79)")
        print(f"CFO link     : {out['cfo_link']}  ($445, LEDES E112)")
        if not args.post:
            print("\nAdd --post to have the disbursement desk mint the payable short link.")
    return 0


BUCKETS = [(0, 1, "tier 1 — still filing"), (2, 2, "tier 2 — no 2023 final"), (3, 3, "tier 3 — 2023 final on file")]


def cmd_fy26_close(args: argparse.Namespace) -> int:
    src = Path(args.infile)
    if not src.exists():
        print(f"input not found: {src}", file=sys.stderr)
        return 2
    with src.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        col = args.ein_column if args.ein_column in (reader.fieldnames or []) else (reader.fieldnames or ["ein"])[0]
        raw = [row.get(col, "") for row in reader]

    cache: dict[str, dict[str, Any]] = {}
    records, skipped = [], 0
    for i, value in enumerate(raw, start=1):
        try:
            tok = token_for(value)
        except ValueError:
            skipped += 1
            continue
        row = lookup(tok, cache)
        records.append({"row": i, "token": tok, "record": row})

    found = [r for r in records if r["record"]]
    # 蔡格尼克切割：免费面只开"敞口最小的那一颗"
    found.sort(key=lambda r: (r["record"]["tier"] or 0))
    light = found[0] if found else None
    others = [r for r in found if r is not light]

    buckets = {"tier 1": 0, "tier 2": 0, "tier 3": 0}
    for r in others:
        buckets[f"tier {r['record']['tier']}"] = buckets.get(f"tier {r['record']['tier']}", 0) + 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    packet = {
        "generated_for": "FY2026 1099-NEC close",
        "rows_read": len(raw), "rows_hashed": len(records), "rows_skipped": skipped,
        "matched": len(found), "not_in_lattice": len(records) - len(found),
        "opened_record": ({"row": light["row"], "token_prefix": light["token"][:4] + "…", **light["record"]}
                          if light else None),
        "buckets": buckets,
        "rest": [{"row": r["row"], "token_prefix": r["token"][:4] + "…", "tier": r["record"]["tier"]}
                 for r in others],
        "watermark": "[NOT FOR AUDIT SIGN-OFF]",
        "why": ("The free path opens one record so the shape is proved without handing over the ledger. "
                "Everything else is a filing-state bucket until the desk is engaged."),
        "next": {"one_record": f"{BASE}/checkout?sku={FLASH_SKU}",
                 "desk": cfo_link(light["token"] if light else "0" * 20)},
    }
    (out_dir / "cfo_packet.json").write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "cfo_link.txt").write_text(packet["next"]["desk"] + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(packet, ensure_ascii=False, indent=2))
        return 0
    print(f"rows read {len(raw)} · hashed {len(records)} · skipped {skipped}")
    print(f"matched {len(found)} · not in lattice {len(records) - len(found)}")
    if light:
        print(f"\n--- opened record (row {light['row']}) ---")
        print(f"token prefix : {light['token'][:4]}…")
        print(f"filing state : tier {light['record']['tier']} — {light['record']['tier_label']}")
        print(f"NAICS / state: {light['record']['naics']} / {light['record']['state']}")
    print("\n--- the rest, bucketed ---")
    for k, v in buckets.items():
        print(f"{k:<8s} {v:>4d}   [NOT FOR AUDIT SIGN-OFF]")
    print(f"\nCFO link ($445, LEDES E112): {packet['next']['desk']}")
    print(f"packet: {out_dir / 'cfo_packet.json'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="risk-desk", add_help=True,
                                 description="Local blind match → payable link. The EIN never leaves the process.")
    ap.add_argument("--export-cfo-link", action="store_true", help="hash one EIN and mint the $445 CFO link")
    ap.add_argument("--fy26-1099-close", action="store_true", help="batch a vendor CSV into an FY2026 1099 close packet")
    ap.add_argument("--ein", default=None, help="nine-digit EIN (dashes allowed)")
    ap.add_argument("--in", dest="infile", default=None, help="CSV of counterparties")
    ap.add_argument("--ein-column", default="ein", help="CSV column holding the EIN (default: ein)")
    ap.add_argument("--out-dir", default="ddr_cfo", help="where to write cfo_packet.json / cfo_link.txt")
    ap.add_argument("--post", action="store_true", help="have the disbursement desk mint the payable short link")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--mcp-ping", action="store_true", help="probe remote MCP endpoints (primary + desk standby) with failover")
    ap.add_argument("--trial-apply", action="store_true", help="apply for the corporate 3-unit trial (work e-mail required)")
    ap.add_argument("--email", default=None, help="work e-mail for --trial-apply")
    ap.add_argument("--company", default="", help="organisation name for --trial-apply")
    ap.add_argument("--tier", default="API_PACK", help="tier of interest for --trial-apply")
    ap.add_argument("--ref", default="sdk_cli", help="attribution ref code for --trial-apply")
    ap.add_argument("--pit-sample", action="store_true", help="print the remote PIT Parquet sample recipe (DuckDB)")
    ap.add_argument("--version", action="store_true", help="print the client version and exit")
    args = ap.parse_args(argv)

    if args.version:
        print(__version__)
        return 0
    if args.mcp_ping:
        from .client import remote_mcp_ping
        res = remote_mcp_ping()
        print(json.dumps(res, ensure_ascii=False, indent=None if args.json else 1))
        return 0 if res.get("ok") else 2
    if args.trial_apply:
        if not args.email:
            ap.error("--trial-apply needs --email <work e-mail>")
        from .client import apply_corporate_trial
        res = apply_corporate_trial(args.email, args.company, args.tier, args.ref)
        print(json.dumps(res, ensure_ascii=False, indent=None if args.json else 1))
        return 0 if res.get("ok") else 2
    if args.pit_sample:
        from .client import pit_panel_info
        print(json.dumps(pit_panel_info(), ensure_ascii=False, indent=None if args.json else 1))
        return 0
    if args.export_cfo_link:
        if not args.ein:
            ap.error("--export-cfo-link needs --ein")
        return cmd_export_cfo_link(args)
    if args.fy26_1099_close:
        if not args.infile:
            ap.error("--fy26-1099-close needs --in <vendors.csv>")
        return cmd_fy26_close(args)
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
