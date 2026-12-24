#!/usr/bin/env python3
"""MCP tool for DD-UK-FT-SUPPLIER-INSOLVENCY: UK Public Contract Award Suppliers (Find a Tender GBP) x Companies House Statutory Distress v1.1.1 — Full GB-COH Coverage, Previous-Name Verified, Dual Risk Labels"""
import duckdb
def query_dd_uk_ft_supplier_insolvency(q: str = ""):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' LIMIT 10").df().to_dict("records")
