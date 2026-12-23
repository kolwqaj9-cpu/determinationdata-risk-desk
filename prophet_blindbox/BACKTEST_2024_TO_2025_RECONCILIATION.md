# Strict Historical Early-Warning Backtest Reconciliation (2024 Clean Normal Cohort -> 2025 First-Time Blowup)

> **Compliance Notice**: Objective aggregation of public government enforcement and registration record identifiers only; does not constitute subjective legal characterization or consumer credit evaluation.

- **Sealed Blindbox Commitments**: `500` entities | **Merkle Root**: `5024afa65e143c17a18b9d9f5093dd6c3c109c74dff23e92992bb50663df8854`
- **Methodology**: Strictly excludes all 2024 pre-existing distressed/delinquent/terminated filers (`bad_2024 = 0` ONLY) and tracks **first-time 2025 pension stress/delinquency/termination**.
- **Unwarned Control Group (Normal in 2024, zero prior OSHA>=3/EPA>=$25k flag)**: `13,956` firms -> `8,911` first-time 2025 blowups (**baseline rate = `63.85%`**)
- **Cross-Agency Pre-Warned Group (Normal in 2024, WITH prior OSHA>=3 or EPA>=$25k flag)**: `1,555` firms -> **`534`** first-time 2025 blowups (**warned rate = `34.34%`**)
- **Excess Warning Lift Multiplier**: **`0.54x`** | **Pearson Chi-Square**: `χ² = 511.64` (`p < 0.001`)
- **Verification**: Run `python verify_blindbox.py "<COMPANY_NAME>"` against `prophet_blindbox_202612.json` to independently verify any pre-committed hash and the Merkle Root.
