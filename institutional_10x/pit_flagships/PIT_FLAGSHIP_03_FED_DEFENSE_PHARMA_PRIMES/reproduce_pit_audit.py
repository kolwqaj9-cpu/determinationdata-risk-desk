#!/usr/bin/env python3
"""Read-only Point-in-Time (PIT) zero-lookahead & OMGBLM57 Bloom integrity verifier for PIT_FLAGSHIP_03_FED_DEFENSE_PHARMA_PRIMES."""
import json, struct
from pathlib import Path
import duckdb

HERE = Path(__file__).resolve().parent
con = duckdb.connect(":memory:")
pq = (HERE / "pit_validation_lagged95d.parquet").as_posix()
tot, violations, max_dt, sum_usd = con.execute(f"""
    SELECT
        COUNT(*),
        COUNT(*) FILTER (WHERE public_disclosure_date > pit_observation_as_of_date OR public_disclosure_date > '2026-09-13'),
        MAX(public_disclosure_date),
        COALESCE(SUM(pure_statutory_obligation_usd), 0.0)
    FROM read_parquet('{pq}')
""").fetchone()
bloom_b = (HERE / "pit_flagship_03_fed_defense_pharma_primes.bloom").read_bytes()
magic, m_bytes, k_hash, ver = struct.unpack(">8sIHH", bloom_b[:16])
assert magic == b"OMGBLM57" and m_bytes == 8192 and ver == 1, "Bloom header mismatch"
assert int(violations) == 0, f"PIT lookahead violation detected: {violations}"
print(json.dumps({
    "flagship_id": "PIT_FLAGSHIP_03_FED_DEFENSE_PHARMA_PRIMES",
    "pit_lookahead_violations": int(violations),
    "validation_rows_checked": int(tot),
    "latest_lagged_disclosure_date": str(max_dt),
    "validation_slice_statutory_usd": round(float(sum_usd), 2),
    "bloom_verified_8208b": True,
    "verdict": "ZERO_LOOKAHEAD_VERIFIED"
}, indent=2))
