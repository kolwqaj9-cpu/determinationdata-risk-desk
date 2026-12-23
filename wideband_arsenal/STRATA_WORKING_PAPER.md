# Cross-Agency Corporate Default Contagion & Regulatory Audit-Threshold Bunching: An Empirical Multi-Register Study (2024-2026)

**Author**: Strata Data LLC Research Desk (`records@determinationdata.com`)  
**Date**: 2026-12-23  
> **Notice**: COMPLIANCE NOTICE: Objective aggregation of public government enforcement, licensing, and registration record identifiers only. Contains zero personal SSNs or private residential phone numbers. Does not constitute legal advice, subjective characterization, or consumer credit reporting.

## Abstract
Fragmented public regulatory registers obscure multi-domain operational distress among mid-market entities. By standardizing corporate stems and numeric identifiers across US federal registers (DOL Form 5500-SF 800,594 filings; OSHA 5.20M inspections; EPA 4.50M records; FMCSA OOS/Revocations 314.7k; IRS-990 167k contractor payment edges) and UK Companies House mortgage charges, we construct an auditable, zero-fanout (Fanout_Ratio = 1.00) entity spine and document: (1) significant bunching at 95-99 pension plan participants below the 100-participant ERISA audit threshold; (2) 2,029 dual-penalty carriers previously invisible due to leading-zero identifier mismatches; and (3) multi-million-dollar institutional payer exposure to heavily penalized contractors.

## Empirical Methodology & Conservation Verification
All cross-register joins enforce Write-Audit-Publish (WAP) cardinality conservation (`Fanout_Ratio == 1.00`) via pre-aggregation prior to entity joining, alongside multi-table corporate-footprint filtering separating mid-market firms from multi-state conglomerates and regulated utilities.

## Interlinked Dataset Series References (Zenodo DOI Mesh)
1. Strata Data LLC (2026). *North Sea Wellbore & Decommissioning Stress Sample (100-row)*. Zenodo. https://doi.org/10.5281/zenodo.25549820
2. Strata Data LLC (2026). *US DOT FMCSA Hazmat Carriers Sample (100-row)*. Zenodo. https://doi.org/10.5281/zenodo.25549827
3. Strata Data LLC (2026). *UK EA Corporate Permits x Enforcement Sample (100-row)*. Zenodo. https://doi.org/10.5281/zenodo.25549992
4. Strata Data LLC (2026). *Norway Sodir North Sea 4D Asset Cliff Sample (100-row)*. Zenodo. https://doi.org/10.5281/zenodo.25549994
5. Strata Data LLC (2026). *UK NESO Grid Queue x EA Hazard Sample (100-row)*. Zenodo. https://doi.org/10.5281/zenodo.25550004
6. Strata Data LLC (2026). *UK Emission-Hazard Mismatch Champion — Gen-3 Law (100-row)*. Zenodo. https://doi.org/10.5281/zenodo.25550008
7. Strata Data LLC (2026). *UK Grid Queue x EA Permits/Waste Stress (Heavyweight V2)*. Zenodo. https://doi.org/10.5281/zenodo.25550160
8. Strata Data LLC (2026). *UK 4-Hop Grid Queue x EA x Companies House x PSC Beneficial Owners*. Zenodo. https://doi.org/10.5281/zenodo.25550561
9. Strata Data LLC (2026). *US 4-Hop FMCSA x MCMIS Crashes x OSHA 5.2M x U0 EIN/DOL (V2 Self-Healed)*. Zenodo. https://doi.org/10.5281/zenodo.25550543
10. Strata Data LLC (2026). *OMEGA 3-Brain Champion: US OSHA 5.2M x MCMIS Crashes x U0 EIN/DOL (100% INNER 3-Hop)*. Zenodo. https://doi.org/10.5281/zenodo.25555809
11. Strata Data LLC (2026). *OMEGA 5-Domain Death Spiral: DOL 5500 x OSHA x MCMIS x U0 x U7*. Zenodo. https://doi.org/10.5281/zenodo.25551001
12. Strata Data LLC (2026). *US 4-Agency Risk Matrix: EPA Penalties x DOL 5500 x OSHA x MCMIS (DD-OMEGA-AUTO-012)*. Zenodo. https://doi.org/10.5281/zenodo.25558003
13. Strata Data LLC (2026). *US Mid-Tier Dual-Penalty Carriers: OOS Orders x Revocations x Highway Crashes x OSHA (DD-OMEGA-AUTO-013)*. Zenodo. https://doi.org/10.5281/zenodo.25557951
14. Strata Data LLC (2026). *US Mid-Tier Pension & Cashflow Stress: DOL Form 5500-SF x OSHA x EPA (DD-OMEGA-AUTO-014)*. Zenodo. https://doi.org/10.5281/zenodo.25558007
15. Strata Data LLC (2026). *IRS-990 Payer-Vendor Risk Contagion: Contract USD x OSHA x EPA (私募信贷违约) (DD-OMEGA-AUTO-015)*. Zenodo. https://doi.org/10.5281/zenodo.25559080
