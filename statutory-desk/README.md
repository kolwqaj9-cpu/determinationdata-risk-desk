# Statutory Data Desk — Methodology Abstract and Verifiable Sample

**Publisher:** Strata Data LLC, Albuquerque, New Mexico, United States
**Publication family:** three entity-level reconciliations of public statutory filings
**Entry point:** https://determinationdata.com/statutory-desk/
**Contact:** records@determinationdata.com
**Engagement model:** strictly written. Email correspondence and self-service browser verification. No introductory calls required.

---

## 1. What this is

Each publication matches two independent statutory universes **at the entity level** and publishes only what survives the intersection. Denominators are counts of distinct statutory filing entities — not rows, not estimates, not model output. Everything is reproducible from public filings by identifier.

Two sheets ship with every publication, physically segregated:

1. **Statutory filing facts** — the reconciled counts and the entity schedule.
2. **Analytical Model Overlay** — model-derived material, clearly labelled, separable at licensing time.

## 2. The three publications

### SD-01 — Institutional Payer & ERISA Audit Gap Dossier

Reconciles Form 990 institutional payer and contractor-outflow records against the ERISA Schedule H Level-2 audit pool, and separately against the ERISA Level-3 adverse or qualified audit registry.

| Quantity | Value |
|---|---|
| Axis A — Form 990 institutional payer and contractor-outflow records | 37,429 |
| Axis B — ERISA Schedule H Level-2 audit pool (plans with 100+ participants) | 2,743 |
| Exact intersection | **929 entities** |
| Verified union | 39,243 |
| Overlap of the smaller pool | 33.87% |
| Tier-1 intersection entities | 1,020 |
| Verified union pool | 39,408 |

### SD-02 — Super-Priority Lien & Distressed Credit Screen

Reconciles franchise disclosure (FDD) lender and large-plan records against the PACA floating trust and CBP customs-lien universe, and separately reconciles PBGC pension-shrinkage sponsors against the same lien universe.

| Quantity | Value |
|---|---|
| Axis A — Franchise disclosure lender and large-plan records | 4,410 |
| Axis B — PACA floating trust and CBP customs-lien universe | 12,404 |
| Exact intersection | **891 entities** |
| Verified union | 15,923 |
| Overlap of the smaller pool | 20.20% |
| Tier-1 intersection entities | 1,363 |
| Verified union pool | 23,238 |

### SD-03 — CPA Peer Review & PBGC Dossier

Reconciles PBGC pension-shrinkage plan sponsors against the ERISA Level-3 adverse or qualified audit registry.

| Quantity | Value |
|---|---|
| Axis A — PBGC pension-shrinkage plan sponsors | 7,601 |
| Axis B — ERISA Level-3 adverse or qualified audit registry | 2,083 |
| Exact intersection | **110 entities** |
| Verified union | 9,574 |
| Overlap of the smaller pool | 5.28% |
| Tier-1 intersection entities | 110 |

## 3. Three redacted proofs

Reproduced verbatim from the live pages. Identifiers are masked to the last four digits; entity names and states are as filed.

```
SD-01   XX-XXX1497  THE PRESIDENT & TRUSTEES OF COLBY COLLEGE           ME
        XX-XXX9205  SANSUM CLINIC                                      CA
        XX-XXX9503  ILLINOIS VALLEY ECONOMIC DEVELOPMENT CORPORATION    IL

SD-02   XX-XXX0067  REISER GROUP SONIC MANAGEMENT CO, LLC    LA
        XX-XXX0388  NEMJ INC.                                NJ
        XX-XXX7525  BLACK ANGUS STEAKHOUSES, LLC             CA

SD-03   XX-XXX6772  ARTSTOCK          ME
        XX-XXX7558  BJC HEALTH SYSTEM  MO
        XX-XXX7327  SHARP HEALTHCARE   CA
```

## 4. Offline verification, no account, no install

Every publication page carries a verification box that runs entirely in the browser with network access declared off (`connect-src 'none'`). Type any nine-digit identifier and it answers one of three ways: on the intersection, in the union only, or absent. Nothing is transmitted and nothing is installed.

- SD-01 — https://determinationdata.com/sd01
- SD-02 — https://determinationdata.com/sd02
- SD-03 — https://determinationdata.com/sd03

## 5. Licensing

| Tier | Price (USD) | Scope |
|---|---|---|
| Departmental P-Card pass | 2,450 | five entities, fully credited toward an annual license |
| Annual reference license | 8,820 (list 9,800) | two physically segregated workbooks |
| Practice-wide desk seat | 9,800 | three seats per metro area, 72-hour e-signed purchase order |

All tiers sit below the federal simplified-acquisition threshold, so a departmental P-Card can clear one without a procurement cycle. Settlement runs through a US Merchant-of-Record rail: Form W-9 invoice, corporate P-Card, or domestic ACH. Where a buyer's charter requires direct supplier ACH without a merchant of record, the publisher furnishes an executed Form W-8BEN-E with an entity-classification memorandum and a classification of the transaction; the buyer's tax adviser governs its own remittance reporting.

## 6. Compliance posture

Compiled exclusively from public statutory filings: Form 990, Form 5500 and its schedules, franchise disclosure records, and federal lien filings. Not a consumer report, not a credit report, not a legal opinion, and not a regulated investment recommendation. Entity-level only; no personal data is resold. Identifier masking in samples is a presentation convention, not anonymisation of the underlying public record.

## 7. Suggested citation

Statutory Data Desk, publications SD-01, SD-02 and SD-03. Strata Data LLC, 2026. https://determinationdata.com/statutory-desk/

## 8. Free-tier screening metadata (2026-12-28)

Any hit from the free blind screen (`local_bloom_blind_probe` / `blind_probe` /
`screen_supplier_list`) returns, in addition to the HIT count:

- `jurisdictions` — two-letter U.S. state / territory codes present in the matched slice;
- `risk_categories` — violation / risk class labels (ERISA Schedule H audit gap, PACA / CBP
  super-priority lien exposure, PBGC pension-shrinkage / peer-review gap, Form 5500 late
  participant remittance);
- `statutory_record_year_range` — public filing period covered by the current snapshot
  (2019–2024);
- `examples_plaintext` — 10 real non-natural-person organisation rows (legal name, jurisdiction,
  risk category, statutory sources), mirrored in `data/sd_free_metadata_10_examples.json`.

Multi-hop controller penetration, same-address shell clustering and the full offline
DuckDB / XLSX dossier remain in the paid tier.

## The eight volumes (0.2.0)

| Code | Reconciliation | Tier-1 entities | Verified union |
|---|---|---|---|
| SD-01 | Form 990 payer records against the ERISA audit registry | 1,020 | 58,980 |
| SD-02 | Statutory super-priority exposure inside borrower universes | 1,363 | 23,238 |
| SD-03 | PBGC shrinkage sponsors against the adverse audit registry | 110 | 10,435 |
| SD-04 | Payer outflows against government financial-note disclosure | 4,983 | 84,769 |
| SD-05 | ERISA Level-2 audit pool against the Level-3 adverse registry | 1,827 | 51,856 |
| SD-06 | Controlled-group contagion across trade-lien and franchise exposure | 1,919 | 67,156 |
| SD-07 | Foundations and grantors against state grant/solicitation limits | 1,307 | 172,444 |
| SD-08 | Critical vendors against pension-shrinkage and dark-plan signals | 1,761 | 92,879 |

Files in this directory: `SD_STATUTORY_DESK_DOSSIER_8VOL.md` (methodology, every per-cell
denominator, and the sixty-cell catalogue), `sd_volumes.csv`, `sd_cells.csv`,
`sd_matrix60.csv`, plus the original three-volume dossier and verification sample.

SD-07 is a State Public Official Record: strictly for grantee pre-disbursement compliance
verification, CPA practice quality control and internal audit workpapers; strictly prohibited for
commercial fundraising solicitation directed at listed plan sponsors or charitable organizations.
