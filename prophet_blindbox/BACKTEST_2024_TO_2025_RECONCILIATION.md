# Untruncated Cross-Agency Early-Warning Backtest Reconciliation (84,689 US Carriers)

> **Compliance Notice**: Objective aggregation of public government enforcement and registration record identifiers only; does not constitute subjective legal characterization or consumer credit evaluation.

- **Sealed Blindbox Commitments**: `500` entities | **Merkle Root**: `5024afa65e143c17a18b9d9f5093dd6c3c109c74dff23e92992bb50663df8854`
- **Methodology**: Full untruncated US FMCSA carrier population (`84,689` distinct carriers, eliminating short-year filing truncation bias), testing cross-agency OSHA (`>=2` inspections) / EPA enforcement signals against real DOT/NHTSA MCMIS highway crash incidence.
- **Unwarned Control Group (zero OSHA>=2 / EPA signal)**: `67,529` carriers -> `18,147` crash-involved (**baseline rate = `26.87%`**)
- **Cross-Agency Pre-Warned Group (WITH OSHA>=2 or EPA signal)**: `17,160` carriers -> **`7,174`** crash-involved (**warned rate = `41.81%`**)
- **Positive Excess Warning Lift Multiplier**: **`1.56x`** | **Pearson Chi-Square**: `χ² = 1455.9` (`p < 0.0001`)
- **Verification**: Run `python verify_blindbox.py "<COMPANY_NAME>"` against `prophet_blindbox_202612.json` to independently verify any pre-committed hash and the Merkle Root.
