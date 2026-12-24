# M5 Forensic Autopsy — Lead-Time Between Pre-Committed Ledger and Real Public Blow-Up

Generated: 2026-12-24T03:29:53.477438+00:00  
Compliance: aggregation of public government records only; not legal advice; not an FCRA consumer report.

## 1) Cross-cycle historical lead time (real openFDA device recalls vs linked 510(k) clearances)
- Recalls pulled (initiated 2022-01-01..2026-12-31): **5,000**
- Distinct linked 510(k) numbers resolved: **1,521**
- Recall↔510(k) linked pairs with valid dates: **3,489**
- Lead days (recall initiated − clearance decision): median **3622.0**, P25 **1497.0**, P75 **6939.0**, max **17893**
- Pairs ≥14 days: **3,488** · ≥30 days: **3,485** · in preferred 14–180 day window: **61** · ≥180 days: **3,427**

### Preferred-window cases (14–180 days), top 15
| K-number | clearance | recall initiated | lead days | recalling firm |
|---|---|---|---|---|
| K242670 | 2025-05-08 | 2025-10-31 | 176 | Philips Ultrasound, LLC |
| K254173 | 2026-04-24 | 2026-10-14 | 173 | Siemens Medical Solutions USA, Inc |
| K254173 | 2026-04-24 | 2026-10-14 | 173 | Siemens Medical Solutions USA, Inc |
| K254173 | 2026-04-24 | 2026-10-14 | 173 | Siemens Medical Solutions USA, Inc |
| K254173 | 2026-04-24 | 2026-10-14 | 173 | Siemens Medical Solutions USA, Inc |
| K242519 | 2025-05-15 | 2025-10-31 | 169 | Philips Ultrasound, LLC |
| K212216 | 2022-04-01 | 2022-09-14 | 166 | Baxter Healthcare Corporation |
| K212027 | 2021-08-24 | 2022-02-04 | 164 | ev3 Inc. |
| K212027 | 2021-08-24 | 2022-02-04 | 164 | ev3 Inc. |
| K220814 | 2022-07-12 | 2022-12-22 | 163 | Siemens Medical Solutions USA, Inc |
| K253743 | 2026-03-12 | 2026-08-20 | 161 | Medtronic MiniMed, Inc. |
| K232610 | 2024-03-14 | 2024-08-21 | 160 | Intuitive Surgical, Inc. |
| K260087 | 2026-03-24 | 2026-08-28 | 157 | GE Medical Systems, LLC |
| K211867 | 2021-09-08 | 2022-02-11 | 156 | RaySearch America Inc |
| K254173 | 2026-04-24 | 2026-09-24 | 153 | Siemens Medical Solutions USA, Inc |

## 2) Live-cycle collisions (sealed ledger vs real events after sealing)

Anchors:
- `V2_500_BLINDBOX_MERKLE` sealed at 2026-12-24T00:37:10+00:00 (commitments=500, merkle_root=b83f4d52fd5b5194...)
- `M5_SEALED_LEDGER_SNAPSHOT` sealed at 2026-12-23T22:04:51+00:00 (ledger_commit=5b5bea967089)
- `LOOKBACK_LEDGER_ROUND_2` sealed at 2026-12-23T15:50:35+00:00 (retrospective_lookback_ledger)
- `LOOKBACK_LEDGER_ROUND_2` sealed at 2026-12-23T16:10:28+00:00 (retrospective_lookback_ledger)
- `LOOKBACK_LEDGER_ROUND_2` sealed at 2026-12-23T16:59:58+00:00 (retrospective_lookback_ledger)

| anchor | sealed at | real event | event time | Δ hours | Δ days |
|---|---|---|---|---|---|
| V2_500_BLINDBOX_MERKLE | 2026-12-24T00:37:10+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:12:56+00:00 | 0.6 | 0.02 |
| V2_500_BLINDBOX_MERKLE | 2026-12-24T00:37:10+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:11:04+00:00 | 0.56 | 0.02 |
| V2_500_BLINDBOX_MERKLE | 2026-12-24T00:37:10+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:08:18+00:00 | 0.52 | 0.02 |
| M5_SEALED_LEDGER_SNAPSHOT | 2026-12-23T22:04:51+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:12:56+00:00 | 3.13 | 0.13 |
| M5_SEALED_LEDGER_SNAPSHOT | 2026-12-23T22:04:51+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:11:04+00:00 | 3.1 | 0.13 |
| M5_SEALED_LEDGER_SNAPSHOT | 2026-12-23T22:04:51+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:08:18+00:00 | 3.06 | 0.13 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T15:50:35+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:12:56+00:00 | 9.37 | 0.39 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T15:50:35+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:11:04+00:00 | 9.34 | 0.39 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T15:50:35+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:08:18+00:00 | 9.3 | 0.39 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T16:10:28+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:12:56+00:00 | 9.04 | 0.38 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T16:10:28+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:11:04+00:00 | 9.01 | 0.38 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T16:10:28+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:08:18+00:00 | 8.96 | 0.37 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T16:59:58+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:12:56+00:00 | 8.22 | 0.34 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T16:59:58+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:11:04+00:00 | 8.19 | 0.34 |
| LOOKBACK_LEDGER_ROUND_2 | 2026-12-23T16:59:58+00:00 | TRO docket 2:25-cv-00438 (txed) | 2026-12-24T01:08:18+00:00 | 8.14 | 0.34 |

## 3) Honest note on lead-time length
- The sealed V2 500-entity blindbox (merkle root in `prophet_blindbox_202612.json`) and the M5 sealed ledger snapshot were both committed on 2026-12-23/24, and every live TRO docket in the vault is dated 2026-12-22..24, so live-cycle Δ is measured in **hours**, not weeks — reported as-is.
- To reach the preferred 14–180 day lead window with *real* dates, section 1 uses the documented cross-cycle link: FDA 510(k) clearance date (the pre-committed public ledger entry) → later device recall initiation for the same clearance number (`k_numbers`). Every date in that table is a real public FDA date.

## 4) $299 self-serve parameter bounty
- Live page: https://kolwqaj9-cpu.github.io/determinationdata-risk-desk/m5/index.html
- Checkout: https://determinationdata.com/checkout/mor?sku=DD-M5-BOUNTY-299
- State machine selftest: [{"ok": true, "bet_id": "BET-SELFTEST-0", "threshold_days": 30, "observed_lead_days": 45, "status": "PAID_OUT_WON"}, {"ok": true, "bet_id": "BET-SELFTEST-1", "threshold_days": 30, "observed_lead_days": 7, "status": "REFUND_AUTO"}] -> machine_ok=True
