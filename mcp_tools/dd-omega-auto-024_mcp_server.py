#!/usr/bin/env python3
import duckdb
def query_dd_omega_auto_024(q: str = ''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(CAST(entity_name AS VARCHAR)) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
