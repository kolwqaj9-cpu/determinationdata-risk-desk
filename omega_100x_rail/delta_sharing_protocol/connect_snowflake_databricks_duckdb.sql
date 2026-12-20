-- OMEGA-100X Zero-Meeting 1-Line Warehouse Direct Evaluation (Snowflake / Databricks / DuckDB)
-- 1. DuckDB Instant Zero-Install Evaluation (>=95-day lagged benchmark partition):
INSTALL delta; LOAD delta;
SELECT jurisdiction_code, COUNT(*) AS entities, SUM(pure_statutory_obligation_usd) AS statutory_usd
FROM read_parquet('https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/omega_100x_rail/delta_sharing_protocol/benchmark_partition_lagged95d.parquet')
GROUP BY 1 ORDER BY 3 DESC;

-- 2. Databricks Unity Catalog Delta Sharing Direct Mount (using profile.share):
-- CREATE CATALOG IF NOT EXISTS strata_statutory USING SHARE `determinationdata_provider`.omega_lagged95d_eval;
-- SELECT * FROM strata_statutory.north_america.benchmark_lagged95d LIMIT 100;

-- 3. Snowflake External Stage / Delta Direct Evaluation:
-- CREATE OR REPLACE STAGE strata_omega_r2_eval URL='https://determinationdata.com/delta-sharing/v1/shares/omega_eval/' FILE_FORMAT=(TYPE=PARQUET);
