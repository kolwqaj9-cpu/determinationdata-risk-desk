# CourtListener radar

Credentialed API, no scraping. **Verified 2026-12-11:** anonymous calls are rejected —
`v4` returns `401 Authentication credentials were not provided`, `v3` returns
`403 Anonymous users don't have permission to access the API`. So the tool requires
`COURTLISTENER_API_TOKEN` and says so instead of failing obscurely.

```bash
export COURTLISTENER_API_TOKEN=<free token from courtlistener.com/profile/api-token/>
python radar.py --check
python radar.py --query 'ERISA AND "fiduciary"' --out radar.jsonl --limit 40
```

`--check` performs auth plus a single-row probe and prints the row it got back, which is
the only honest definition of "the integration works".

## Why pair it with the filing lattice

| Signal | What it tells you | Lag |
|---|---|---|
| Form 5500 stops being filed (tier 2) | The sponsor's plan record went quiet | Weeks to months |
| Appellate opinion naming the sponsor | The dispute is now public and durable | Months to years |

A vendor file built only on the first signal is early but fragile; built only on the second
it is late but certain. This repository ships both so a reviewer can see the join.
