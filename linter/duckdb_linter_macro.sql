-- DuckDB remote zero-upload linter macro (reads public hash-prefix parquet; only hash prefixes are fetched)
-- Usage: INSTALL httpfs; LOAD httpfs;
--        SELECT * FROM screen_supplier_name('G F TRUCKING INC');
CREATE OR REPLACE MACRO linter_hash(name) AS
  substr(sha256('STRATA_TROJAN_LINTER_V1::' || trim(regexp_replace(upper(CAST(name AS VARCHAR)), '[^A-Za-z0-9]+', ' ', 'g'))), 1, 20);
CREATE OR REPLACE MACRO screen_supplier_name(name) AS TABLE
  SELECT h, r AS record_id, s AS severity, t AS risk_tag, d AS legal_window_days, k AS source_sku, o AS official_ref_available
  FROM read_parquet('https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/linter/linter_index.parquet')
  WHERE h = linter_hash(name);
