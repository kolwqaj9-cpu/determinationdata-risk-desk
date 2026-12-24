#!/usr/bin/env python3
import duckdb
def query_dd_f2_au_mining_zophc_04(q: str = ''):
    return duckdb.sql("SELECT * FROM 'sample_100.parquet' WHERE UPPER(CAST(reach_asset_id AS VARCHAR)) LIKE '%' || UPPER(?) || '%' LIMIT 10", params=[q]).df().to_dict('records')
