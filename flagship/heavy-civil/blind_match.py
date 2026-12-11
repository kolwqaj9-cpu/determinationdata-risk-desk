#!/usr/bin/env python3
"""Foundation, Structure & Building Exterior Contractors — local blind match (NAICS 2381).

The vendor list never leaves this machine. Only SHA-256 digests are compared.
Requires: duckdb (pip install duckdb). No network call is made by this script.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys

SALT = "DDR-PD-2026"
NAICS = "2381"
VERTICAL = "heavy-civil"
UNLOCK_20 = "https://determinationdata.com/pricing?tier=pro_pack_20&src=blind_match&utm_source=CH-A01&v=heavy-civil"
UNLOCK_250 = "https://determinationdata.com/pricing?tier=institutional_250&src=blind_match&utm_source=CH-A01&v=heavy-civil"


def h(ein: str) -> str:
    digits = "".join(c for c in str(ein) if c.isdigit()).zfill(9)
    return hashlib.sha256((SALT + ":" + digits).encode()).hexdigest().upper()


def load_vendors(path: str):
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            key = (row.get("ein_hash") or "").strip().upper()
            if not key and row.get("ein"):
                key = h(row["ein"])
            if key:
                out.append((row.get("vendor_id") or row.get("name") or "vendor", key))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vendors", required=True)
    ap.add_argument("--lattice", required=True)
    ap.add_argument("--min-tier", type=int, default=2)
    args = ap.parse_args()

    vendors = load_vendors(args.vendors)
    if not vendors:
        print("no usable ein / ein_hash column in the vendor file")
        return 2

    import duckdb
    con = duckdb.connect(database=":memory:")
    keys = [k for _, k in vendors]
    con.execute("CREATE TABLE v(vendor_id VARCHAR, ein_sha256_hash VARCHAR)")
    con.executemany("INSERT INTO v VALUES (?, ?)", [(n, k) for n, k in vendors])
    rows = con.execute(
        "SELECT v.vendor_id, l.signal_tier, l.state FROM v "
        "JOIN read_parquet(?) l USING (ein_sha256_hash) WHERE l.signal_tier >= ? "
        "ORDER BY l.signal_tier DESC", [args.lattice, args.min_tier]).fetchall()
    con.close()

    print("vertical             : %s (NAICS %s)" % (VERTICAL, NAICS))
    print("vendors submitted    : %d" % len(keys))
    print("matched vendors      : %d" % len({r[0] for r in rows}))
    print("high-signal hits     : %d   (signal_tier >= %d)" % (len(rows), args.min_tier))
    if rows:
        print("hit detail           : " + ", ".join("%s:tier%d/%s" % r for r in rows[:8]))
        print("unlock (20 credits)  : " + UNLOCK_20)
        print("unlock (250 credits) : " + UNLOCK_250)
    else:
        print("no hit at this tier — a clean result is also a result")
    return 0


if __name__ == "__main__":
    sys.exit(main())
