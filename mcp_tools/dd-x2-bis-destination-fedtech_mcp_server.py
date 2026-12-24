#!/usr/bin/env python3
"""MCP tool for DD-X2-BIS-DESTINATION-FEDTECH: BIS Entity List Destination-Country Exposure x US Federal Sensitive-Technology Contracts (Clean-Substitute Peers)"""
import duckdb
def query_dd_x2_bis_destination_fedtech(q: str = ""):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' LIMIT 10").df().to_dict("records")
