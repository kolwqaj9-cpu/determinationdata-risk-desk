# Dataset Tear-Sheet — Statutory Data Desk

**Vendor:** Strata Data LLC (Albuquerque, NM, United States)
**Catalogue listing target:** dataset aggregation & discovery
**Contact:** records@determinationdata.com
**Self-service verification:** https://determinationdata.com/statutory-desk/
**Terms of engagement:** Strictly Written. Email Correspondence & Self-Service Zero-Egress Browser Verification — No Introductory Calls Required

---

## 1. What this dataset family is

Three reconciled publications that match two independent statutory universes at the **entity level**, then publish only what survives the intersection. Every count is a count of distinct statutory filing entities — not rows, not an estimate, not a model output. Model-derived material is physically segregated on a second sheet and labelled *Analytical Model Overlay*.

| Code | Publication | Axis A | Axis B | Tier-1 intersection | Verified union | Overlap of smaller pool |
|---|---|---|---|---|---|---|
| SD-01 | Institutional Payer & ERISA Audit Gap Dossier | Form 990 institutional payer and contractor-outflow records (37,429) | ERISA Schedule H Level-2 audit pool (2,743) | **929** entities / **1,020** Tier-1 entities | 39,243 / 39,408 | 33.87% |
| SD-02 | Super-Priority Lien & Distressed Credit Screen | Franchise disclosure (FDD) lender and large-plan records (4,410) | PACA floating trust and CBP customs-lien universe (12,404) | **891** entities / **1,363** Tier-1 entities | 15,923 / 23,238 | 20.20% |
| SD-03 | CPA Peer Review & PBGC Dossier | PBGC pension-shrinkage plan sponsors (7,601) | ERISA Level-3 adverse or qualified audit registry (2,083) | **110** entities | 9,574 | 5.28% |

SD-01 and SD-02 each reconcile a **second** axis pair in addition to the one shown (SD-01: Form 990 payers × ERISA Level-3 adverse registry; SD-02: PBGC pension-shrinkage sponsors × PACA/CBP).

## 2. Why a data buyer would care

- **Dual exposure is the product.** A single-axis screen tells you a firm has a signal. The intersection tells you the firm has two independent signals that a counterparty, auditor, or credit committee must price simultaneously — and that set is small enough to work by name.
- **Reproducible denominators.** Every identifier is masked to the last four digits in the sample, but the full identifier set is reproducible from public filings. No proprietary blend, no scraped-inference-only rows.
- **Two sheets, physically segregated.** Statutory filing facts on one sheet; analytical model overlay on the other. A buyer can license the facts and discard the overlay, or the reverse.

## 3. Package and price points

| Tier | Price | Scope |
|---|---|---|
| Departmental P-Card pass | $2,450 | 5 entities, fully credited toward an annual license |
| Annual reference license | $8,820 (list $9,800) | Two physically segregated workbooks |
| Practice-wide desk seat | $9,800 | Three seats per metro area, 72-hour e-signed purchase order |

All three tiers sit below the federal simplified-acquisition threshold. Settlement runs through a US Merchant-of-Record rail (Form W-9 invoice, corporate P-Card, or domestic ACH).

## 4. Verification without a call

Every publication page ships a browser-side verification box that runs with network access declared off (`connect-src 'none'`). A reviewer types any nine-digit identifier and receives one of three answers: on the intersection, in the union only, or absent. Nothing is transmitted, nothing is installed, no account is created.

- SD-01 — https://determinationdata.com/sd01
- SD-02 — https://determinationdata.com/sd02
- SD-03 — https://determinationdata.com/sd03

## 5. Sample rows (identifiers masked to the last four digits)

Reproduced verbatim from the live SD-01 page (entity name, state, identifier masked to four digits):

```
SD-01   XX-XXX1497  THE PRESIDENT & TRUSTEES OF COLBY COLLEGE           ME
        XX-XXX9205  SANSUM CLINIC                                      CA
        XX-XXX9503  ILLINOIS VALLEY ECONOMIC DEVELOPMENT CORPORATION    IL
```

## 6. Compliance posture

Compiled exclusively from public statutory filings (Form 990, Form 5500 and its schedules, franchise disclosure records, federal lien filings). Not a consumer report, not a credit report, not a legal opinion, and not a regulated investment recommendation. No personal data is resold; entity-level only.

---

*Listing inquiries and sample requests: records@determinationdata.com — written correspondence only.*
