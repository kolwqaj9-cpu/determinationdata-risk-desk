# M5 Forensic Lead-Time Autopsy — v3 (Stage 3 anti-tautology rebuild)

Generated: 2026-12-24T11:02:14.175968+00:00

## What changed vs Stage 2
- Stage 2 computed `recall_date − 510(k)_clearance_date` (median 3,622 days). A 510(k) clearance is a *normal approval milestone*, not a warning signal — that was a tautology and has been removed.
- v3 accepts only **explicitly negative signals** and **explicitly negative explosions**, linked by an entity-level hard key, with `14 <= t_explosion − t_signal <= 365` days.

## Chain-level results

| chain | signal (negative) | explosion (negative) | hard key | cases | median lead (d) | hazard lift | perm p |
|---|---|---|---|---|---|---|---|
| FDA_DEVICE_MAUDE_TO_RECALL | maude_adverse_event_cluster | openfda_device_recall | firm | 688 | 77.5 | 4.12 | 0.002 |
| FDA_DRUG_FAERS_TO_CLASS_I_II_RECALL | faers_serious_adverse_event_cluster | drug_Class_II_recall | app | 8 | 87.0 | 1.47 | 0.0399 |
| NHTSA_COMPLAINT_TO_RECALL | nhtsa_crash_fire_complaint_cluster | nhtsa_safety_recall | nissan|rogue|2021 | 12 | 60.5 | 3.93 | 0.002 |

Combined permutation: cases=708, baseline_mean_hits=165.376, hazard_lift=4.28, p=0.002

Overall lead days: median **76.0**, P25 **41.0**, P75 **177.0**, min **14**, max **363**.

## Top 10 cases with official verification links

| # | lead days | chain | entity | t_signal | t_explosion | signal URL | explosion URL |
|---|---|---|---|---|---|---|---|
| 1 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0097-2026%22 |
| 2 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0099-2026%22 |
| 3 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0096-2026%22 |
| 4 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0100-2026%22 |
| 5 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0098-2026%22 |
| 6 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0079-2026%22 |
| 7 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0095-2026%22 |
| 8 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0094-2026%22 |
| 9 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0092-2026%22 |
| 10 | 363 | FDA_DEVICE_MAUDE_TO_RECALL | Boston Scientific Corporation | 2024-08-22 | 2025-08-20 | https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20039908 | https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0091-2026%22 |

## Methodology
- **Table A (signal)**: MAUDE adverse-event reports (`date_received`) for the same firm+product code, at least 2 reports inside the 14–365-day pre-recall window; the latest report in that window is `t_signal`. NHTSA crash/fire/injury complaints (`dateComplaintFiled`), at least 2 in-window; FAERS serious reports (`receivedate`), at least 3 in-window.
- **Table B (explosion)**: openFDA device recall (`event_date_initiated`), NHTSA safety recall (`ReportReceivedDate`), drug enforcement Class I/II recall (`recall_initiation_date`).
- **Hard keys**: firm token + FDA product code; `make|model|modelYear`; FDA application number. No city / province / country joins.
- **Hazard lift**: explosion dates permuted across entities 500×, fixed seed 20261224; `lift = observed / mean(permutation hits)`; `p = (1 + #{perm >= obs}) / (1 + 500)`.
- **Honest limits**: MAUDE query is capped at 100 reports per firm+product-code group (openFDA hard cap); device recall API does not expose a recall class field, so the explosion is any device recall; the 365-day cap right-truncates the lead-time distribution by design.

## Compliance
Aggregation of public government records only. Not legal advice. Not an FCRA consumer report.
