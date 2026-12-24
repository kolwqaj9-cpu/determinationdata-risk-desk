# determinationdata-statutory-desk (v0.3.0)

Zero-upload supplier risk linter — CLI + MCP stdio server + DuckDB macros. Pure Python stdlib (no requests).

## Install

```bash
pip install -U determinationdata-statutory-desk
determinationdata-statutory-desk scan companies.txt
```

- Local hashing: `entity_hash = SHA-256("STRATA_TROJAN_LINTER_V1::" + norm(name))[:20]` — names never leave the machine.
- 256 static shards (`bucket_00.json` .. `bucket_ff.json`), per-record HKDF-SHA256 + AES-256-GCM, zero plaintext.
- Protocol: local hash -> shard match -> sorted `batch_lock_id` -> PoW (`sha256(batch_lock_id + ":" + nonce)` starts with `0000`) -> `POST /api/linter/lock-and-reveal-first` (1 free decrypted record) -> after `$149` settlement `GET /api/linter/claim-paid-keys?batch_lock_id=...` returns remaining per-record keys.

## CLI

```bash
determinationdata-statutory-desk scan companies.txt [--api https://determinationdata.com] [--shards ...] [--cache DIR]
determinationdata-statutory-desk claim <batch_lock_id>
dd-linter-mcp          # stdio JSON-RPC MCP server: screen_supplier_list, claim_paid_keys, linter_manifest
```

## DuckDB

```sql
-- load duckdb_linter_macro.sql from the installed package
SELECT * FROM strata_linter_screen((SELECT name FROM read_csv('companies.csv')));
```

## Compliance

Aggregation of public government records only. Not legal advice. Not an FCRA consumer report.
