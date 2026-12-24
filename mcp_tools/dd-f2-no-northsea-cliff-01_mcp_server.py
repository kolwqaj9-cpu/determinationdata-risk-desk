#!/usr/bin/env python3
import duckdb
def query_dd_f2_no_northsea_cliff_01(q: str = ''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(CAST(operator_entity AS VARCHAR)) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
