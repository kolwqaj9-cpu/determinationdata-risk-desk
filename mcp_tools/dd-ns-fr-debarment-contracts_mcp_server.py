#!/usr/bin/env python3
"""MCP tool for DD-NS-FR-DEBARMENT-CONTRACTS: Federal Register Debarment/Suspension Notices x Federal Contract Agency Exposure"""
import duckdb
def query_dd_ns_fr_debarment_contracts(q: str = ""):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' LIMIT 10").df().to_dict("records")
