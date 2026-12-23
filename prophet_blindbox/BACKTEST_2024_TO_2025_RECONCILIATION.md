# Historical Early-Warning Backtest Reconciliation (2024 Pre-Warning -> 2025 DOL Form 5500 Blowups)

> **Compliance Notice**: Objective aggregation of public government enforcement and registration record identifiers only; does not constitute subjective legal characterization or consumer credit evaluation.

- **Sealed Blindbox Commitments**: `500` entities | **Merkle Root**: `5024afa65e143c17a18b9d9f5093dd6c3c109c74dff23e92992bb50663df8854`
- **2025 Total Distinct DOL 5500-SF Filers**: `63,794` | **Baseline 2025 Stress/Termination/Delinquency Rate**: `39.74%` (`25,352` firms)
- **Pre-2025 Multi-Inspection Warning Cohort (`>=3` OSHA inspections)**: `6,069` filers -> **`1,440`** hit 2025 pension stress/delinquency/termination (**`23.73%`**, **`0.6x`** lift vs baseline!)
- **Verification**: Run `python verify_blindbox.py "<COMPANY_NAME>"` against `prophet_blindbox_202612.json` to independently verify any pre-committed hash and the Merkle Root.
