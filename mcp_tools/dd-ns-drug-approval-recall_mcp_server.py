#!/usr/bin/env python3
"""MCP tool for DD-NS-DRUG-APPROVAL-RECALL: FDA Drug Approval x Enforcement Recall Brand/Sponsor Collision"""
import duckdb
def query_dd_ns_drug_approval_recall(q: str = ""):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' LIMIT 10").df().to_dict("records")
