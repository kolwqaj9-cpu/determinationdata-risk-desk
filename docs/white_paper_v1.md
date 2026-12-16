# Cross-Department Statutory Public-Record Reconciliation and Offline SHA-256 Blind Verification

**Reference specification v1.0 — 2026-12-16**
Publisher: Strata Data LLC (brand: Determination Data), Albuquerque, New Mexico, USA.
Desk: https://desk.determinationdata.com/ · Main: https://determinationdata.com/statutory-desk/

## 1. Scope

This note specifies a business-to-business reference method for reconciling U.S. federal and state
statutory public records at entity level across six departments, without moving client identifiers
to a remote service. The method is used by the Statutory Data Desk published at
desk.determinationdata.com and by the statutory-desk workpapers at determinationdata.com.

Six industry desks:

| Seat | Desk | Primary record trails | URL |
|---|---|---|---|
| P1 | Turnaround, DIP Financing & Withdrawal-Cliff | federal de-obligations, UCC/lien and tax-warrant filings | https://desk.determinationdata.com/seats/p1.html |
| P2 | ERISA Form 5500 & Single-Audit CPA | Form 5500 delinquency, funding deficiency, Single Audit findings | https://desk.determinationdata.com/seats/p2.html |
| P3 | Commercial Surety, Bond & OSHA/UCC Lien MGA | FMCSA insurance cancellations, OSHA severe violations, contractor licences | https://desk.determinationdata.com/seats/p3.html |
| P4 | Healthcare Compliance & Federal Audit MGA | LEIE exclusions, NPPES registry status, federal healthcare audit exposure | https://desk.determinationdata.com/seats/p4.html |
| P5 | Environmental Liability & ESG Underwriting | EPA ECHO/NPDES non-compliance, TCEQ and MSHA/OSHA enforcement | https://desk.determinationdata.com/seats/p5.html |
| P6 | Portfolio Trustee, Equipment Finance & Cross-Border Look-Through | registered-agent wholesale entities, long-tail obligors, cross-border registries | https://desk.determinationdata.com/seats/p6.html |

## 2. Reference index and record model

The public reference index is a 256-bucket static blind index. A bucket file (00.json .. ff.json)
stores rows with the following fields: opaque workpaper ID (w), lowercase SHA-256 fingerprint (f),
fingerprint namespace (k: EIN, UEI, LEI, DOT, NPI, CRD, CIK, OSHA establishment key, borrower
name, name+state, or hash-only UID), state (st), industry seat (s), distinct cross-track signal
count (tc), exposure band rank (eb 0-6), and latest event month (ev). It contains no full legal
names, no natural-person PII, no plaintext tax identifiers, no exact dollar amounts and no source
case numbers. See https://desk.determinationdata.com/data_dictionary.html.

## 3. Fingerprint and offline lookup

Client-side computation (Web Crypto SHA-256), with public salt `STRATA_BLIND_V2_PUBLIC`:

    key_fp(kt, v)   = sha256_hex(salt + "|K|" + kt + "|" + normalize(kt, v))
    name_fp(st, nm) = sha256_hex(salt + "|N|" + st + "|" + normalize_name(nm))
    uid_fp(uid)     = sha256_hex(salt + "|U|" + uid)
    bucket          = fp[0:2]

The buyer normalizes identifiers locally, computes fingerprints in the browser, and fetches only
bucket prefixes. The raw portfolio is never uploaded. The browser tool is at
https://desk.determinationdata.com/portfolio_blind_match.html.

## 4. Cross-department workflow

1. Define the portfolio and the seat (P1-P6) or multi-seat scope.
2. Compute fingerprints client-side; join to bucket rows; collect candidate workpaper IDs.
3. Order the matching statutory workpaper (single entity PS-00, vertical snapshot PS-01,
   portfolio unlock PS-02, annual monitoring PS-02B, institutional seat PS-03; full matrix at
   https://determinationdata.com/statutory-desk/pricing.html).
4. Receive the workpaper with source citations and RFC 3161 timestamped proof as PDF + CSV.
5. Standard static packs and publications are delivered electronically within 14 calendar days
   of cleared payment (https://determinationdata.com/delivery.html).

## 5. Compliance boundaries

- Business-to-business use only; not a consumer report and not FCRA-regulated consumer data.
- Not legal, audit, tax or investment advice. An indicator means a filing pattern did not
  reconcile; it is not an allegation of wrongdoing.
- All engagement is asynchronous in written form (Asynchronous Written Desk Only).
- Institutional orders settle by US domestic ACH or Fedwire against a PDF Commercial Invoice;
  banking details are issued only on the formal invoice and are never posted publicly
  (https://determinationdata.com/statutory-desk/invoice.html).

## 6. Citation

Strata Data LLC. (2026). Cross-Department Statutory Public-Record Reconciliation and Offline
SHA-256 Blind Verification — Reference Specification v1.0. Determination Data.
Concept DOI: 10.5281/zenodo.25177349
