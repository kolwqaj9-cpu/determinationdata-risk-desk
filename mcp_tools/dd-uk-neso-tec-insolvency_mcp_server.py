#!/usr/bin/env python3
"""MCP tool for DD-UK-NESO-TEC-INSOLVENCY: UK Grid Connection Queue (NESO TEC Register MW) x Companies House Statutory Distress v1.1 — Name-Consistency Scored, Previous-Name Aligned, Dual Quality Flags"""
import duckdb
def query_dd_uk_neso_tec_insolvency(q: str = ""):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' LIMIT 10").df().to_dict("records")
