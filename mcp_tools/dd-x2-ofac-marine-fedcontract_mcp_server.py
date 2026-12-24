#!/usr/bin/env python3
"""MCP tool for DD-X2-OFAC-MARINE-FEDCONTRACT: OFAC Shadow-Fleet Exposure x US Federal Marine Contracts x Payer-Cut Residual (Clean-Substitute Shortlist)"""
import duckdb
def query_dd_x2_ofac_marine_fedcontract(q: str = ""):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' LIMIT 10").df().to_dict("records")
