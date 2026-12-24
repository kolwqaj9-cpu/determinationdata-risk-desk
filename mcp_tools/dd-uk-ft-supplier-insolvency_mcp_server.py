#!/usr/bin/env python3
import duckdb
def query_dd_uk_ft_supplier_insolvency(q: str = ''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(CAST(supplier_name AS VARCHAR)) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
