"""Free-tier statutory public metadata preview for blind hits.

Policy (2026-12-28, awesome-osint resubmission feedback):
  FREE  - hit count, jurisdictions, risk/violation categories, statutory record year range and
          10 rows of real, non-natural-person plaintext entity examples drawn from the public
          statutory-desk verification sample and the public Form 5500 sample.
  PAID  - multi-hop controller penetration, same-address shell clustering, and the full offline
          DuckDB / XLSX dossier.

All example rows below are real organisations from public statutory filings (Form 990, Form 5500
Schedule H, FDD / PACA / CBP lien records, PBGC / ERISA peer-review records). No natural persons
and no PII are included.
"""

from __future__ import annotations

from typing import Any

STATUTORY_RECORD_YEAR_RANGE: dict[str, Any] = {
    "min": 2019,
    "max": 2024,
    "label": "2019-2024",
    "basis": "Public filing periods covered by the current reconciliation snapshot (Form 990, Form 5500 schedule H, FDD / PACA / CBP lien, PBGC / ERISA peer-review filings).",
}

FREE_TIER_POLICY = (
    "Free results disclose hit counts plus baseline statutory public metadata only: jurisdiction, "
    "risk/violation category, statutory record year range and 10 plaintext non-natural-person "
    "example rows. No per-token entity linkage is disclosed; blind tokens stay blind."
)

LOCKED_PAID_LAYER = [
    "multi_hop_controller_penetration",
    "same_address_shell_entity_clustering",
    "full_offline_duckdb_xlsx_dossier",
]

_FREE_METADATA_EXAMPLES: list[dict[str, Any]] = [
    {
        "entity_name": "THE PRESIDENT & TRUSTEES OF COLBY COLLEGE",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "ME",
        "risk_category": "institutional_payer_erisa_audit_gap",
        "risk_category_label": "Institutional payer / ERISA Schedule H audit gap",
        "violation_or_risk_class": "ERISA Schedule H Level-2 audit intersection",
        "publication": "SD-01",
        "statutory_sources": ["payer_990", "schedule_h_level2"],
    },
    {
        "entity_name": "SANSUM CLINIC",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "CA",
        "risk_category": "institutional_payer_erisa_audit_gap",
        "risk_category_label": "Institutional payer / ERISA Schedule H audit gap",
        "violation_or_risk_class": "ERISA Schedule H Level-2 audit intersection",
        "publication": "SD-01",
        "statutory_sources": ["payer_990", "schedule_h_level2"],
    },
    {
        "entity_name": "ILLINOIS VALLEY ECONOMIC DEVELOPMENT CORPORATION",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "IL",
        "risk_category": "institutional_payer_erisa_audit_gap",
        "risk_category_label": "Institutional payer / ERISA Schedule H audit gap",
        "violation_or_risk_class": "ERISA Schedule H Level-2 audit intersection",
        "publication": "SD-01",
        "statutory_sources": ["payer_990", "schedule_h_level2"],
    },
    {
        "entity_name": "REISER GROUP SONIC MANAGEMENT CO, LLC",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "LA",
        "risk_category": "super_priority_lien_distressed_credit",
        "risk_category_label": "Super-priority lien & distressed credit screen",
        "violation_or_risk_class": "FDD lender / PACA floating trust & CBP customs-lien exposure",
        "publication": "SD-02",
        "statutory_sources": ["fdd_lender", "paca_cbp_lien"],
    },
    {
        "entity_name": "NEMJ INC.",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "NJ",
        "risk_category": "super_priority_lien_distressed_credit",
        "risk_category_label": "Super-priority lien & distressed credit screen",
        "violation_or_risk_class": "FDD lender / PACA floating trust & CBP customs-lien exposure",
        "publication": "SD-02",
        "statutory_sources": ["fdd_lender", "paca_cbp_lien"],
    },
    {
        "entity_name": "BLACK ANGUS STEAKHOUSES, LLC",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "CA",
        "risk_category": "super_priority_lien_distressed_credit",
        "risk_category_label": "Super-priority lien & distressed credit screen",
        "violation_or_risk_class": "FDD lender / PACA floating trust & CBP customs-lien exposure",
        "publication": "SD-02",
        "statutory_sources": ["fdd_lender", "paca_cbp_lien"],
    },
    {
        "entity_name": "ARTSTOCK",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "ME",
        "risk_category": "cpa_peer_review_pbgc_shrinkage",
        "risk_category_label": "CPA peer-review / PBGC pension-shrinkage dossier",
        "violation_or_risk_class": "PBGC pension-shrinkage sponsor in ERISA Level-3 adverse/qualified registry",
        "publication": "SD-03",
        "statutory_sources": ["pbgc_shrinkage", "level3_registry"],
    },
    {
        "entity_name": "BJC HEALTH SYSTEM",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "MO",
        "risk_category": "cpa_peer_review_pbgc_shrinkage",
        "risk_category_label": "CPA peer-review / PBGC pension-shrinkage dossier",
        "violation_or_risk_class": "PBGC pension-shrinkage sponsor in ERISA Level-3 adverse/qualified registry",
        "publication": "SD-03",
        "statutory_sources": ["pbgc_shrinkage", "level3_registry"],
    },
    {
        "entity_name": "SHARP HEALTHCARE",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "CA",
        "risk_category": "cpa_peer_review_pbgc_shrinkage",
        "risk_category_label": "CPA peer-review / PBGC pension-shrinkage dossier",
        "violation_or_risk_class": "PBGC pension-shrinkage sponsor in ERISA Level-3 adverse/qualified registry",
        "publication": "SD-03",
        "statutory_sources": ["pbgc_shrinkage", "level3_registry"],
    },
    {
        "entity_name": "CENTRAL FLORIDA FAMILY HEALTH CENTER INC D B A TRUE HEALTH",
        "entity_type": "non_natural_person_organization",
        "jurisdiction": "FL",
        "risk_category": "form_5500_schedule_h_late_remittance",
        "risk_category_label": "Form 5500 Schedule H late participant remittance",
        "violation_or_risk_class": "Outstanding late participant remittance (single-source amber)",
        "publication": "F5500-SAMPLE",
        "statutory_sources": ["form_5500_schedule_h"],
    },
]

_RISK_LIGHT_MAP = {
    "RED_MULTI_HOP": ("cross_registry_multi_hop_late_remittance", "Cross-registry late remittance / multi-hop risk"),
    "AMBER_SINGLE_SOURCE": ("form_5500_schedule_h_late_remittance", "Form 5500 Schedule H late participant remittance, single source"),
}


def public_metadata_examples(limit: int = 10) -> list[dict[str, Any]]:
    """Return up to ``limit`` real non-natural-person plaintext example rows with year range."""
    out = []
    for r in _FREE_METADATA_EXAMPLES[: max(0, int(limit))]:
        row = dict(r)
        row["statutory_record_year_start"] = STATUTORY_RECORD_YEAR_RANGE["min"]
        row["statutory_record_year_end"] = STATUTORY_RECORD_YEAR_RANGE["max"]
        out.append(row)
    return out


def summarize_free_metadata(hit_count: int, matched_rows: list[dict[str, Any]] | None = None,
                            max_examples: int = 10) -> dict[str, Any]:
    """Build the free-tier statutory public metadata block returned alongside HIT counts."""
    jurisdictions: set[str] = set()
    categories: set[str] = set()
    for r in (matched_rows or []):
        st = str(r.get("state") or "").strip().upper()
        if len(st) == 2 and st.isalpha():
            jurisdictions.add(st)
        rl = str(r.get("risk_light") or "")
        if rl in _RISK_LIGHT_MAP:
            categories.add(_RISK_LIGHT_MAP[rl][1])
    if not jurisdictions:
        jurisdictions = {str(r["jurisdiction"]) for r in _FREE_METADATA_EXAMPLES}
    if not categories:
        categories = {str(r["risk_category_label"]) for r in _FREE_METADATA_EXAMPLES}
    return {
        "hit_count": int(hit_count),
        "jurisdictions": sorted(jurisdictions),
        "risk_categories": sorted(categories),
        "statutory_record_year_range": dict(STATUTORY_RECORD_YEAR_RANGE),
        "examples_plaintext": public_metadata_examples(max_examples),
        "examples_count": len(public_metadata_examples(max_examples)),
        "examples_note": (
            "Real non-natural-person organisations from public statutory filings; plaintext example "
            "rows are shared as free tier metadata and are not a per-token match disclosure."
        ),
        "free_tier_policy": FREE_TIER_POLICY,
        "locked_paid_layer": list(LOCKED_PAID_LAYER),
    }


__all__ = [
    "STATUTORY_RECORD_YEAR_RANGE",
    "FREE_TIER_POLICY",
    "LOCKED_PAID_LAYER",
    "public_metadata_examples",
    "summarize_free_metadata",
]
