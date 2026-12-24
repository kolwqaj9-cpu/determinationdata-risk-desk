-- Strata zero-plaintext linter macros (DuckDB >= 1.1, httpfs or local file)
-- Public index columns: h (entity hash), r (tier), w (window days), n (nonce b64), c (AES-256-GCM ciphertext b64)
-- Plaintext names/IDs are NEVER in the public parquet. Screening = local hash join only.
CREATE OR REPLACE MACRO strata_linter_norm(s) AS upper(regexp_replace(trim(CAST(s AS VARCHAR)), '[^A-Za-z0-9]+', ' ', 'g'));
CREATE OR REPLACE MACRO strata_linter_hash(s) AS substr(sha256(('STRATA_TROJAN_LINTER_V1::' || strata_linter_norm(s))), 1, 20);
-- Remote index (13 MB ciphertext-only parquet on GitHub raw)
CREATE OR REPLACE MACRO strata_linter_index() AS TABLE
  SELECT * FROM read_parquet('https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/linter/linter_index.parquet');
-- Screen a table of names: returns matched hashes with tier/window; decrypt via https://determinationdata.com/api/linter/lock-and-reveal-first
CREATE OR REPLACE MACRO strata_linter_screen(names_table) AS TABLE
  SELECT n.name, strata_linter_hash(n.name) AS entity_hash, i.r AS risk_tier, i.w AS window_days_left, i.n AS nonce_b64, i.c AS ciphertext_b64
  FROM names_table AS n
  JOIN strata_linter_index() AS i ON i.h = strata_linter_hash(n.name);
