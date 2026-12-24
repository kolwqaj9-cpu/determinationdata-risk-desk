-- Determination Data (Strata Data LLC) — DuckDB Community Extension SQL Macro Pack
-- Public-record regulatory screening macros (non-FCRA, 17 U.S.C. 105)
CREATE OR REPLACE MACRO strata_norm_entity(s) AS TRIM(REGEXP_REPLACE(UPPER(COALESCE(s,'')), '[^A-Z0-9]+', ' ', 'g'));
CREATE OR REPLACE MACRO strata_audit_cliff_95_99(n) AS (TRY_CAST(n AS INTEGER) BETWEEN 95 AND 99);
CREATE OR REPLACE MACRO strata_tro_hotspot_tier(court) AS CASE LOWER(COALESCE(court,'')) WHEN 'ilnd' THEN 'TIER1_NDIL' WHEN 'flsd' THEN 'TIER1_SDFL' WHEN 'nysd' THEN 'TIER1_SDNY' ELSE 'FEDERAL' END;
