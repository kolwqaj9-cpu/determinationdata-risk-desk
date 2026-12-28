"""Determination Data — Cross-Registry Risk Desk (public extract client, SDK 0.7.0).

Zero-key access to the public 1,000-row sample of the U.S. federal filing
late-remittance register, plus the V2.1 hosted surfaces: OpenAPI, MCP manifest,
idempotent unlock, self-serve corporate trial, the 5-year PIT panel Parquet and
free-tier statutory public metadata previews on any screening hit.

    >>> from determinationdata_risk_desk import lookup_entity, apply_corporate_trial
    >>> lookup_entity("levain")[0]["late_amt_usd"]
    18882.0

Not a consumer report. Business-to-business use. No PII.
"""

from .client import (
    BASE_URL,
    BLIND_PROBE_URL,
    COLUMNS,
    DISPUTE_URL,
    MCP_CONFIG_URL,
    MCP_ENDPOINTS,
    METHOD_URL,
    OEM_TRIAL_URL,
    OPENAPI_URL,
    PIT_EXAMPLE_SQL,
    PIT_SAMPLE_URL,
    SAMPLE_URL,
    SELF_SERVE_URL,
    UNLOCK_URL,
    __version__,
    apply_corporate_trial,
    blind_probe,
    entities_by_state,
    get_mcp_config,
    get_openapi,
    load_sample,
    lookup_entity,
    parse_csv,
    pit_panel_info,
    pit_panel_query,
    remote_mcp_ping,
    sample_info,
    unlock_evidence,
)
from .free_metadata import (  # noqa: E402
    FREE_TIER_POLICY,
    LOCKED_PAID_LAYER,
    STATUTORY_RECORD_YEAR_RANGE,
    public_metadata_examples,
    summarize_free_metadata,
)

__all__ = [
    "BASE_URL",
    "BLIND_PROBE_URL",
    "COLUMNS",
    "DISPUTE_URL",
    "MCP_CONFIG_URL",
    "MCP_ENDPOINTS",
    "METHOD_URL",
    "OEM_TRIAL_URL",
    "OPENAPI_URL",
    "PIT_EXAMPLE_SQL",
    "PIT_SAMPLE_URL",
    "SAMPLE_URL",
    "SELF_SERVE_URL",
    "UNLOCK_URL",
    "__version__",
    "apply_corporate_trial",
    "blind_probe",
    "entities_by_state",
    "get_mcp_config",
    "get_openapi",
    "load_sample",
    "lookup_entity",
    "parse_csv",
    "pit_panel_info",
    "pit_panel_query",
    "remote_mcp_ping",
    "sample_info",
    "unlock_evidence",
    "FREE_TIER_POLICY",
    "LOCKED_PAID_LAYER",
    "STATUTORY_RECORD_YEAR_RANGE",
    "public_metadata_examples",
    "summarize_free_metadata",
]
