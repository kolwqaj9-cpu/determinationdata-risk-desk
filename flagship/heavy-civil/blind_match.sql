-- blind_match.sql — the same join as plain SQL (DuckDB 1.x+).
-- The vendor table stays local; only the hash column is compared.
--
-- Measured base for NAICS 2381: 1,388 distinct filing
-- entities, termination-marked filings 2.94%, 2-year sponsor
-- attrition 12.07%.

CREATE OR REPLACE TEMP TABLE vendors AS
SELECT * FROM read_csv_auto('demo_vendors_hashed.csv');

-- one-line join: this is the entire product surface
SELECT v.vendor_id,
       l.signal_tier,
       l.state,
       l.openddr_verify_url
FROM vendors v
JOIN read_parquet('sample_lattice.parquet') l
  USING (ein_sha256_hash)
WHERE l.signal_tier >= 2
ORDER BY l.signal_tier DESC, v.vendor_id;

-- Count first, then decide whether a dossier is worth 2 credits.
SELECT count(*) AS matched,
       sum(CASE WHEN signal_tier = 3 THEN 1 ELSE 0 END) AS tier3,
       sum(CASE WHEN signal_tier = 2 THEN 1 ELSE 0 END) AS tier2
FROM vendors v
JOIN read_parquet('sample_lattice.parquet') l USING (ein_sha256_hash)
WHERE l.signal_tier >= 2;
