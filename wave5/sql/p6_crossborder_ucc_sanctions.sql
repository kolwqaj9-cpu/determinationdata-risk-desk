-- Strata Statutory Radar v27 · persona pack: P6 · Portfolio Trustee / Cross-border (p6_crossborder_ucc_sanctions)
-- Remote query over HTTPS (DuckDB httpfs). Lake: 250,000 rows (150,000 hash-masked + 100,000 single-fact public corporate records).
INSTALL httpfs; LOAD httpfs;
SET enable_blob_file_caching = false;

-- 1) persona slice size
SELECT count(*) AS rows, count(DISTINCT ref_id) AS refs, min(last_violation) AS first_seen, max(last_violation) AS last_seen
FROM 'https://determinationdata.com/lake/strata_statutory_radar_public_v27.parquet'
WHERE persona = 'p6_crossborder_ucc_sanctions';

-- 2) top penalty-bearing public facts
SELECT ref_id, state, sector, source, last_violation, penalty_usd, exposure_band, unlock_workpaper_url
FROM 'https://determinationdata.com/lake/strata_statutory_radar_public_v27.parquet'
WHERE persona = 'p6_crossborder_ucc_sanctions' AND penalty_usd IS NOT NULL AND penalty_usd > 0
ORDER BY penalty_usd DESC LIMIT 100;

-- 3) hash-masked core records by band
SELECT exposure_band, track_count, count(*) AS n
FROM 'https://determinationdata.com/lake/strata_statutory_radar_public_v27.parquet'
WHERE persona = 'p6_crossborder_ucc_sanctions' AND row_type = 'core_masked'
GROUP BY 1,2 ORDER BY 1,2;

-- 4) same slice from the Hugging Face mirror
SELECT count(*) FROM 'https://huggingface.co/datasets/shjkv/statutory-desk-public-reference/resolve/main/data/p6_crossborder_ucc_sanctions.parquet';
