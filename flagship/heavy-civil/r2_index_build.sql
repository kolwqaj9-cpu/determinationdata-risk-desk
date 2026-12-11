-- r2_index_build.sql — build the public lattice for NAICS 2381.
-- FIVE columns. Nothing else may ever be added without a schema review.
--   ein_sha256_hash  one-way, salted, uppercase hex
--   naics_sector     4-digit NAICS of the filing entity
--   state            sponsor mailing state
--   signal_tier      3 = final filing in latest year, 2 = sponsor went silent, 1 = ordinary
--   openddr_verify_url  public verification endpoint (no entity name in the URL)
--
-- Source is opened read-only; the output is written to the build directory only.

COPY (
  WITH s AS (
    SELECT ein,
           max(SPONS_DFE_MAIL_US_STATE) AS st,
           max(CASE WHEN year = 2023 THEN 1 ELSE 0 END) AS in_latest,
           max(CASE WHEN year = 2023 AND final = 1 THEN 1 ELSE 0 END) AS final_latest
    FROM read_parquet('F:/500s/deliver/2026-11-25_1351_第三路_结构重组链/out/plan_year.parquet')
    WHERE substr(BUSINESS_CODE, 1, 4) = '2381' AND ein IS NOT NULL
    GROUP BY ein
  )
  SELECT upper(sha256(concat('DDR-PD-2026:', lpad(ein, 9, '0')))) AS ein_sha256_hash,
         '2381' AS naics_sector,
         coalesce(st, 'NA') AS state,
         CAST(CASE WHEN final_latest = 1 THEN 3 WHEN in_latest = 0 THEN 2 ELSE 1 END AS INTEGER) AS signal_tier,
         concat('https://determinationdata.com/verify?h=', substr(lower(sha256(concat('DDR-PD-2026:', lpad(ein, 9, '0')))), 1, 20)) AS openddr_verify_url
  FROM s
) TO 'lattice_heavy-civil.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
