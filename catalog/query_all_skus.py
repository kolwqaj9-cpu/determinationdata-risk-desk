#!/usr/bin/env python3
"""1-command quick browser for all live Determination Data 100-row public samples."""
import json, sys, urllib.request
CAT = 'https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/catalog/sku_catalog.json'
def main():
    q = (sys.argv[1] if len(sys.argv) > 1 else '').lower()
    data = json.loads(urllib.request.urlopen(CAT, timeout=15).read().decode('utf-8'))
    for it in data.get('registry', []):
        blob = (it.get('sku','') + ' ' + it.get('title','')).lower()
        if q in blob:
            print(f"{it['sku']} | {it.get('full_rows',0):,} rows | Checkout: https://determinationdata.com/checkout/mor?sku={it['sku']} | HF: {it.get('hf_url','')} | DOI: {it.get('zenodo_doi_url','')}")
if __name__ == '__main__':
    main()
