#!/usr/bin/env python3
"""MCP tool for DD-TRO-FREEZE-01: US Federal Schedule-A IP/TRO Seller Escrow Freeze Early-Warning Radar"""
import duckdb
def query_dd_tro_freeze_01(q: str = ''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(CAST(plaintiff_brand_stem AS VARCHAR)) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
