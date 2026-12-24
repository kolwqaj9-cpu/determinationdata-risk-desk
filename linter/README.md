# Zero-Upload Trojan Linter v3 (per-record HKDF + AES-256-GCM)

- Public shards: `shards/bucket_00.json .. bucket_ff.json` (256 buckets, prefix = first 2 hex of `entity_hash`)
- Public index: `linter_index.parquet` (columns `h,r,w,n,c` only — ciphertext, zero plaintext names / official IDs)
- Crypto: `record_key = HKDF-SHA256(master_secret, salt="STRATA_LINTER_HKDF_V1", info="record:"+h)[:32]`; payload encrypted with AES-256-GCM, AAD = `h`, 96-bit random nonce. Master secret lives only in the Cloudflare Worker secret `M2_MASTER_SECRET`.
- Screen: hash names locally → fetch only the needed 2-hex buckets → hits are sorted → `batch_lock_id = SHA-256(sorted(hits).join(","))[:32]`.
- Reveal: `POST https://determinationdata.com/api/linter/lock-and-reveal-first {batch_lock_id, hits, nonce}` (PoW: `sha256(bid+":"+nonce)` starts with `0000`, 30 reveals/hour/IP). Returns ONLY the first hit's single-record key.
- Pay & unlock: `$149` checkout at `https://determinationdata.com/checkout/mor?sku=DD-LINTER-149&batch_lock_id=<id>`; webhook / offline HMAC receipt marks the batch PAID; `GET https://determinationdata.com/api/linter/claim-paid-keys?batch_lock_id=<id>` returns the remaining keys.
- Clients: `index.html` (browser WebCrypto), `linter_cli.py`, `linter_mcp_server.py`, `duckdb_linter_macro.sql`, `linter_notebook.ipynb`.
