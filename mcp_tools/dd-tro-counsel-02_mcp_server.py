#!/usr/bin/env python3
"""MCP tool for DD-TRO-COUNSEL-02: US Federal IP/TRO Multi-Defendant Defense Counsel Docket & Brand Velocity Feed"""
import duckdb
def query_dd_tro_counsel_02(q: str = ''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(CAST(plaintiff_brand_stem AS VARCHAR)) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
