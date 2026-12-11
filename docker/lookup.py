"""ddr lookup - hash locally, read one shard, print the row."""
import hashlib
import json
import sys
import urllib.request

SALT = "DDR-PD-2026"
BASE = "https://determinationdata.com"
TIER = {3: "2023 final return on file", 2: "no 2023 filing on record",
        1: "still filing, 2023 not final"}


def main(argv):
    if len(argv) != 2:
        print("usage: ddr-lookup <nine-digit-ein>")
        return 2
    digits = "".join(c for c in argv[1] if c.isdigit())
    if len(digits) != 9:
        print("need nine digits")
        return 2
    digest = hashlib.sha256(f"{SALT}:{digits}".encode()).hexdigest().upper()
    token = digest[:20].lower()
    with urllib.request.urlopen(
            f"{BASE}/blind-index/verify-index/{digest[:2]}.json", timeout=20) as r:
        shard = json.load(r)
    row = shard.get(token)
    if not row:
        print(f"{token} not in lattice")
        return 1
    print(f"{token}  sector={row[0]}  state={row[2]}  {TIER.get(row[1], row[1])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
