---
name: ddr-blind-match
description: Match a counterparty against the Determination Data hashed federal filing lattice without transmitting its EIN. Use when a task asks whether a U.S. organisation is still filing DOL/EBSA Form 5500, has lapsed, or has OSHA/federal-award exposure, and when producing vendor-risk evidence for an audit.
---

# DDR blind match

You are matching entity identifiers against a published, hashed lattice. The whole point
of the product is that the identifier never crosses the wire. Keep it that way.

## Steps

1. **Collect identifiers locally.** If the user gives you names only, ask for EINs; do not
   guess them. A guessed EIN produces a confident, wrong answer.
2. **Hash locally.**
   `sha256("DDR-PD-2026:" + ein.zfill(9))`, upper-case. Token = first 20 chars, lower-case.
3. **Fetch one shard per two-character prefix**, not one request per row:
   `https://determinationdata.com/blind-index/verify-index/<prefix>.json`
4. **Read the row.** `{token: [naics_sector, signal_tier, state]}`.
5. **Report per entity** with the token, not the EIN, and with the tier expanded:
   - 3 → filed a 2023 final return (plan closed)
   - 2 → no 2023 filing at all, despite prior-year filings (the gap is the signal)
   - 1 → still filing
   - absent → not in the 25 published verticals; **not** a clean bill

## Hard rules

- Never call `/verify/?h=` with an EIN — it takes the token only.
- Never describe tier 2 as "delinquent" in a client-facing artefact; describe what the
  filing record shows and let the reader conclude.
- Never present this as a credit score, a licence check, or a debarment check.
- If a shard 404s or the network fails, report the failure. Do not synthesise a row.

## Bulk work

For more than a few hundred entities use the parquet directly:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT ein_sha256_hash, naics_sector, state, signal_tier
FROM read_parquet('https://determinationdata.com/blind-index/openddr_blind_index.parquet')
WHERE ein_sha256_hash IN (SELECT upper(sha256('DDR-PD-2026:' || lpad(e,9,'0'))) FROM my_eins);
```
