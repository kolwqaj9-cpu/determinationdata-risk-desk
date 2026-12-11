# Foundation, Structure & Building Exterior Contractors — local blind-match kit

`CH-A01` · `S1-01` (heavy-civil) · NAICS `2381`
Listing target: `Enterprise intranet (DuckDB CLI / Python / PowerShell)` · attribution `?utm_source=CH-A01&v=<vertical_slug>`
Sample lattice for this code: 300 hashed rows, five columns, no names.

### Retainage, the payment bond, and who actually absorbs a sub's cash failure

Money on a heavy-civil job moves against a schedule of values, and the tail of every line item is held back until acceptance. A foundation or exterior envelope subcontractor that runs dry in the second year of a three-year build does not leave the schedule — it stays on site, keeps a crew, and stops funding the things nobody photographs: health and welfare contributions, apprenticeship hours, the trust-fund remittance that arrives quarterly.

The prime's prequalification file measures the things a surety measures, which is balance sheet, bonding capacity and experience modification. It does not measure whether the sub kept its own plan filings current, and that omission is where the Miller Act bond quietly turns into the general contractor's problem: the surety pays a claim and then looks down the chain for a party that was already showing distress in a public record months earlier.

This code holds 1,388 distinct filers and 6,461,360 covered lives. The median plan is 160 participants and the ninetieth percentile reaches 1694.4, so the population is not one scale of company — it is a long tail of single-state operators sitting under a handful of large ones. Final-marked filings run 2.94% and two-year sponsor attrition 12.07%; a base that thins at that pace while bids keep coming in is the specific pattern a prequalification reviewer is trying to see before award, not after a claim. CA leads the 2023 population with 97 filings, then TX (78), PA (67), OH (61), and a reviewer sampling only the first state is testing one filing culture rather than the code.

## How the join runs

The buyer keeps their vendor file. `blind_match.py` reads it in place, hashes the
identifier column with the same salt the published lattice uses, and joins on the
digest — so the comparison happens without the list ever being transmitted.
`blind_match.sql` is the identical join written for a team that would rather read
SQL than trust a script. The included demo list is already hashed, which means
the first run works with the network cable unplugged.

```bash
python blind_match.py --vendors demo_vendors_hashed.csv --lattice sample_lattice.parquet
```

It prints a count, a tier split and two links. It does not print a name, and it
cannot, because the lattice does not contain one.

## Folder contents

| file | role |
|---|---|
| `blind_match.py` | the join; prints counts and links only |
| `blind_match.sql` | same join, DuckDB SQL |
| `r2_index_build.sql` | rebuilds the five-column public lattice |
| `sample_lattice.parquet` | this code's real rows, hashed |
| `demo_vendors_hashed.csv` | twenty hashed rows so run one is offline |
| `r2_index_schema.json` | field-by-field schema and the leak rules |
| `unlock_links.json` | the two unlock paths, attribution attached |
| `risk_ledger.json` | the jury demo: two red, four neutral |

## The five-column rule

`ein_sha256_hash`, `naics_sector`, `state`, `signal_tier`, `openddr_verify_url`.
Nothing else is published, ever. No name, no address, no money, no plan
identifier. An unpaid reader cannot invert the lattice back to an entity; a paid
reader gets the dossier inside their own account, with a signature they can
recompute.

## Statutory anchors for this code

- **Miller Act, 40 U.S.C. §§ 3131–3134** (US-Federal) — Payment-bond security requirement on federal construction contracts above threshold; bond claim is a statutory substitute for lien rights.
- **Tex. Tax Code § 171.255** (TX) — Responsible-person liability: a corporate officer/director is personally liable for franchise tax the corporation failed to pay before forfeiture.
- **Cal. Lab. Code § 218.7** (CA) — Direct contractor is jointly and severally liable for subcontractor wage, fringe-benefit and interest claims on a construction project.

## Price

- **USD 79** — one flash audit, one entity, signed digest, creditable for 14 days
- **USD 680** — professional pack, 20 credits, a deep dossier debits 2
- **USD 6,800** — institutional annual licence, 250 credits, US ACH invoice with W-9
- **USD 480 / year** — green-shield badge for the vendor proving standing

Public administrative filing records only. Not a consumer eligibility product.
Outside 15 U.S.C. §1681 et seq.
