# Untruncated Cross-Agency Early-Warning Backtest Reconciliation (V2 Anti-Rainbow Blindbox)

> **Compliance Notice**: Objective aggregation of public government enforcement and registration record identifiers only; does not constitute subjective legal characterization or consumer credit evaluation.

- **Sealed Blindbox Commitments (V2)**: `500` entities (per-entity 128-bit secret salt held offline; zero salts published) | **Merkle Root**: `b83f4d52fd5b5194f63a04e1dc439b28bb1b54dd5fd9d758709d6b295ce6a4db`
- **Methodology**: Full untruncated US FMCSA carrier population (`84,689` distinct carriers), testing cross-agency OSHA (`>=2` inspections) / EPA enforcement signals against real DOT/NHTSA MCMIS highway crash incidence.
- **Unwarned Control Group (zero OSHA>=2 / EPA signal)**: `67,529` carriers -> `18,147` crash-involved (**baseline rate = `26.87%`**)
- **Broad Pre-Warned Group (OSHA>=2 or EPA)**: `17,160` carriers -> **`7,174`** crash-involved (**warned rate = `41.81%`**, **lift = `1.56x`**, `χ² = 1455.9`, `p < 0.0001`)
- **Sealed Top-500 Blindbox Cohort (FMCSA-matched subset)**: `27` matched carriers -> **`12`** crash-involved (**Top-500 crash rate = `44.44%`**, **Top-500 excess lift = `1.65x`** vs unwarned baseline)
- **Verification**: Run `python verify_blindbox.py "<COMPANY_NAME>" "<REVEALED_SALT>"` upon unboxing to cryptographically prove pre-commitment against the immutable GitHub Merkle Root.
