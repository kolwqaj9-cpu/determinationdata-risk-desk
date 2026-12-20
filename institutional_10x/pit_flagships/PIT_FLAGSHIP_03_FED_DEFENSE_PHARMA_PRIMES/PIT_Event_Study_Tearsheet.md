# PIT_FLAGSHIP_03_FED_DEFENSE_PHARMA_PRIMES — Institutional Point-in-Time Statutory Contagion Tearsheet

## 1. Panel Specification & Zero-Lookahead Construction
- **Flagship Universe**: Federal Defense, Aerospace & Healthcare/Pharma Prime Contractors Clawback & FCA PIT Panel
- **Target Institutional Seat**: Healthcare/Defense Long-Short Institutional Desks & M&A Special Counsel
- **Distinct Bridged Issuers (`CIK`)**: `24` | **Dated PIT Event Observations**: `24`
- **Cumulative Verified Pure Statutory Obligations**: `$1,516,223,529.23` (single-entity capped at `$500M`; zero loan principal, zero grant expenditure, zero accounting asset proxies)
- **Hierarchy Penetration Sources**: SEC Form 10-K Exhibit-21 Subsidiary Trees (`14,885` filings), GLEIF Level-2 Who-Owns-Whom (`675,105` parent edges), USAspending Conglomerate Hierarchy, and Cryptographic `EIN` Crosswalks.
- **Strict Point-in-Time (`PIT`) Invariant**: Every subsidiary fine, federal contract clawback, ERISA delinquency, and tax warrant is stamped strictly with its initial government public posting date (`public_disclosure_date <= pit_observation_as_of_date`). Validation sample frozen at `<= 2026-09-13` (`>=95-day` lag) with **`0` lookahead violations**.

## 2. Historical SEC Form 8-K Material Event Lead-Time Study (Objective Realization)
- **Historical Observation Window**: `2022-01-01` through `2026-12-17` across SEC Form 8-K Items `1.03` (Bankruptcy), `2.04` (Triggering Events / Acceleration), `2.06` (Material Impairments), `3.01` (Delisting), and `4.02` (Non-Reliance on Financials).
- **Empirical Lead-Time Distribution**: Across `233` negative Form 8-K filings examined, subsidiary-level statutory enforcement records preceded public Form 8-K disclosures by a **median of `162.0` calendar days** (interquartile range `218.0` days; `33` corroborated pre-filing sequences).
- **Local One-Command Verification**: Run `python reproduce_pit_audit.py` to verify zero lookahead violations on `pit_validation_lagged95d.parquet` and validate the `8,208`-byte `OMGBLM57` salted Bloom index.

## 3. Asynchronous Institutional Licensing (`$48,000 - $96,000 / yr`)
- **100% Written Asynchronous Fulfillment** (zero phone calls, zero video demos, zero raw unlagged trial dumps).
- **Annual Institutional PIT Feed & Full `.duckdb` Historical Archive**: `$48,000/year` single-pod license (`$96,000/year` firm-wide multi-pod license) via Airwallex USD corporate wire quoting memo `AWX-ORD-PIT_FLAGSHIP_03_FED_DEFENSE_` (inquiries: records@determinationdata.com).
