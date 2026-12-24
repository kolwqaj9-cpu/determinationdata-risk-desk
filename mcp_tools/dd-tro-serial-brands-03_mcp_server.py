#!/usr/bin/env python3
import duckdb
def query_tro_serial_brands(q=''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(plaintiff_brand_stem) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
