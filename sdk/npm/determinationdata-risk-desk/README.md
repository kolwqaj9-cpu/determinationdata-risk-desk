# determinationdata-risk-desk (v0.3.0)

Zero-upload supplier risk linter — native Node.js (>=18), **no Python**, WebCrypto AES-256-GCM.

- Local hashing: `entity_hash = SHA-256("STRATA_TROJAN_LINTER_V1::" + norm(name))[:20]` — your supplier names never leave the machine.
- Static shards: 256 buckets (`bucket_00.json` .. `bucket_ff.json`), **per-record HKDF keys**, zero plaintext names, zero shared static keys.
- Protocol: hash locally → fetch only needed shards → sort matched hashes → `batch_lock_id = SHA-256(sorted_hashes.join(","))[:32]` → tiny PoW (`sha256(batch_lock_id + ":" + nonce)` starts with `0000`) → `POST /api/linter/lock-and-reveal-first` (returns exactly one per-record key `record_key_1`, decrypted locally) → after `$149` settlement, `GET /api/linter/claim-paid-keys?batch_lock_id=...` returns the remaining keys.

## CLI

```bash
npx determinationdata-risk-desk scan companies.txt
npx determinationdata-risk-desk scan companies.txt --json
npx determinationdata-risk-desk claim <batch_lock_id>
npx determinationdata-risk-desk manifest
npx determinationdata-risk-desk mcp
```

`companies.txt` is one legal name per line. The first hit is decrypted automatically (free). Remaining sealed records unlock at:
`https://determinationdata.com/checkout/mor?sku=DD-LINTER-149&batch_lock_id=<id>`

## MCP server (stdio JSON-RPC)

```json
{
  "mcpServers": {
    "determinationdata-risk-desk": {
      "command": "npx",
      "args": ["-y", "determinationdata-risk-desk", "mcp"]
    }
  }
}
```

Tools: `screen_supplier_list`, `claim_paid_keys`, `linter_manifest`.

## Programmatic

```js
const dd = require('determinationdata-risk-desk');
const res = await dd.scanAndReveal(['ACME TRADING LIMITED'], { reveal: true });
console.log(res.revealed_first.plaintext);
```

## Env

`DD_LINTER_API` (default `https://determinationdata.com`), `DD_LINTER_SHARDS`, `DD_LINTER_MANIFEST`, `DD_LINTER_CACHE`.

## Compliance

Aggregation of public government records only. Not legal advice. Not an FCRA consumer report.
