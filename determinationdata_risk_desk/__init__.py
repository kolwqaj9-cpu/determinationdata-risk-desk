"""Determination Data — Cross-Registry Risk Desk (public extract client).

Zero-key access to the public 1,000-row sample of the U.S. federal filing
late-remittance register.

    >>> from determinationdata_risk_desk import lookup_entity
    >>> lookup_entity("levain")[0]["late_amt_usd"]
    18882.0

Not a consumer report. Business-to-business use. No PII.
"""

from .client import (
    BASE_URL,
    COLUMNS,
    DISPUTE_URL,
    METHOD_URL,
    SAMPLE_URL,
    __version__,
    entities_by_state,
    load_sample,
    lookup_entity,
    parse_csv,
    sample_info,
)

__all__ = [
    "BASE_URL",
    "COLUMNS",
    "DISPUTE_URL",
    "METHOD_URL",
    "SAMPLE_URL",
    "__version__",
    "entities_by_state",
    "load_sample",
    "lookup_entity",
    "parse_csv",
    "sample_info",
]
