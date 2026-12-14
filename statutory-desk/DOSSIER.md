# Statutory Data Desk — Methodology Abstract and Verifiable Sample

**Publisher:** Strata Data LLC, Albuquerque, New Mexico, United States  
**Publication family:** eight entity-level reconciliations of public statutory filings  
**Entry point:** https://determinationdata.com/statutory-desk/  
**Contact:** records@determinationdata.com

## 1. What is counted

Every number in this package is a count of **distinct statutory filing entities**, never rows,
never filings, never estimates. An entity is identified by its filing identity (employer
identification number or filing key) resolved across the source families listed below. Where a
single legal person files under several names, the legal form is used once.

## 2. The eight publications

| Code | Reconciliation | Cells | Tier-1 entities | Verified union | Peak cell overlap | Short link |
|---|---|---|---|---|---|---|
| SD-01 | Institutional Payer Records against the ERISA Audit Registry | 3 | 1,020 | 58,980 | 41.57% | https://determinationdata.com/sd01 |
| SD-02 | Statutory Super-Priority Exposure inside Borrower Universes | 3 | 1,363 | 23,238 | 20.20% | https://determinationdata.com/sd02 |
| SD-03 | PBGC Pension-Shrinkage Sponsors against the Adverse Audit Registry | 2 | 110 | 10,435 | 5.61% | https://determinationdata.com/sd03 |
| SD-04 | Institutional Payer Outflows against Government Financial-Note Disclosure | 3 | 4,983 | 84,769 | 27.47% | https://determinationdata.com/sd04 |
| SD-05 | ERISA Level-2 Audit Pool against the Level-3 Adverse Registry | 4 | 1,827 | 51,856 | 87.71% | https://determinationdata.com/sd05 |
| SD-06 | Controlled-Group Contagion across Trade-Lien and Franchise Exposure | 3 | 1,919 | 67,156 | 8.59% | https://determinationdata.com/sd06 |
| SD-07 | Private Foundations and Institutional Grantors against State Grant Limits | 2 | 1,307 | 172,444 | 4.91% | https://determinationdata.com/sd07 |
| SD-08 | Critical Vendor Outflows against Pension-Shrinkage and Dark-Plan Signals | 4 | 1,340 | 92,879 | 8.13% | https://determinationdata.com/sd08 |

## 3. The primary cell of each publication

| Code | Axis A | Axis B | A entities | B entities | Exact | Union | Overlap of smaller |
|---|---|---|---|---|---|---|---|
| SD-01 | Form 990 institutional payer and contractor-outflow records | ERISA Schedule H Level-2 audit pool (100+ participants) | 37,429 | 2,743 | 929 | 39,243 | 33.87% |
| SD-02 | Franchise disclosure (FDD) lender and large-plan records | PACA floating trust and CBP customs-lien universe | 4,410 | 12,404 | 891 | 15,923 | 20.2% |
| SD-03 | PBGC pension-shrinkage plan sponsors | ERISA Level-3 adverse or qualified audit registry | 7,601 | 2,083 | 110 | 9,574 | 5.28% |
| SD-04 | Form 990 institutional payer and contractor-outflow records | Government financial-note disclosure records | 37,429 | 18,138 | 4,983 | 50,584 | 27.47% |
| SD-05 | ERISA Schedule H Level-2 audit pool (100+ participants) | ERISA Level-3 adverse or qualified audit registry | 2,743 | 2,083 | 1,827 | 2,999 | 87.71% |
| SD-06 | Form 990 institutional payer and contractor-outflow records | ECA controlled-group cluster registry | 37,429 | 15,926 | 1,009 | 52,346 | 6.34% |
| SD-07 | Form 990-PF private foundation filings | State registry and tax-ban official record | 117,309 | 19,025 | 934 | 135,400 | 4.91% |
| SD-08 | Form 990 welded-vendor and won-contract records | PBGC pension-shrinkage plan sponsors | 20,451 | 7,601 | 467 | 27,585 | 6.14% |

## 4. Method

1. Each axis is rebuilt from its own statutory source family and reduced to a set of filing
   identities; the counts on each axis are the size of that set.
2. The intersection is the set intersection of the two identity sets; the union is the set union.
3. `Overlap of smaller` is the intersection divided by the smaller of the two axis counts.
4. `tier1_entities` is the count of distinct entities across **all core cells** of the volume
   whose cross-source identity is verified to tier 1 against a second independent attribute of
   the same filing — not a subset of any single cell's intersection, so it may exceed that
   cell's exact intersection.
5. Every rate in this abstract is recomputable from `sd_denominators.csv` and `sd_cells.csv`.
6. The sixty-pair catalogue in `sd_matrix60.csv` lists sixty non-empty cross-reconciliation
   pairs across the fourteen statutory universes: the 24 volume cells plus 36 additional
   custom-extraction pairs.

## 5. Verification sample

`sd_verification_sample.csv` reproduces nine entities exactly as they appear on the live pages,
with the filing identifier masked to the last four digits. Each publication page carries a
zero-egress verifier: the tab declares `connect-src 'none'` and tests a nine-digit identifier or a
company name against compressed bit arrays in the browser, so no entity list is ever published in
readable form.

## 6. Compliance posture

Compiled exclusively from public statutory filings: Form 990 and Form 990-PF, Form 5500 and its
schedules, PACA trust and customs-bonded principal registrations, franchise disclosure records,
pension benefit guarantee filings, franchise disclosure documents (FDD) and federal lien filings.
Not a consumer report, not a credit report, not a legal opinion, not a regulated investment
recommendation. Entity-level only; no personal data is resold. Identifier masking in samples is a
presentation convention, not anonymisation of the underlying public record.

SD-07 reconciles a state-level grant and solicitation-ban registry and is a **State Public Official
Record**: strictly for grantee pre-disbursement compliance verification, CPA practice quality
control, and internal audit workpapers. Strictly prohibited for commercial fundraising solicitation
directed at listed plan sponsors or charitable organizations.

## 7. Suggested citation

Statutory Data Desk, publications SD-01 to SD-08. Strata Data LLC, 2026.
https://determinationdata.com/statutory-desk/

Archived copy (always the latest version): concept DOI 10.5281/zenodo.25177349
