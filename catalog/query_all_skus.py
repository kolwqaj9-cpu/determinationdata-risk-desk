#!/usr/bin/env python3
"""Determination Data — Unified Catalog Query CLI with Empirical Odds & P-Card Memo."""
import argparse, json, urllib.request
CATALOG_URL = 'https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/catalog/sku_catalog.json'
EMPIRICAL_ODDS = {'m5_combined_lift': 4.28, 'm5_cases': 708, 'm5_median_lead_days': 76, 'prophet_v3_oos_lift': 1.65, 'ots_bitcoin_block': 980846}
EXEC_PCARD_MEMO = (
    'EXECUTIVE P-CARD MEMO: Matched public statutory enforcement/insolvency dataset (M5 4.28x hazard lift across 708 cases, '
    'median 76d lead). Self-serve $149 evaluation slice (100% credited toward $1,980 full workpaper within 30d): '
    'https://determinationdata.com/checkout/mor?sku=DD-LINTER-149&card_usd=149&rail=card&ref=gh_cli_hit'
)
SAFE_HARBOR_OFFER = {
    'summary': '0 hits matched. Issue a Bitcoin OTS Block #980,846 Safe-Harbor Clean Attestation ($149) or browse 4,030 zero-violation Positive CapEx peers ($1,980).',
    'safe_harbor_149_url': 'https://determinationdata.com/checkout/mor?sku=DD-SAFE-HARBOR-149&card_usd=149&rail=card&workpaper=safeharbor&ref=gh_cli_clean',
    'clean_capex_1980_url': 'https://determinationdata.com/checkout/mor?sku=DD-CLEAN-CAPEX-1980&rail=card&ref=gh_cli_clean',
}
def query_catalog(q=''):
    data = json.loads(urllib.request.urlopen(CATALOG_URL, timeout=15).read().decode('utf-8'))
    reg = data.get('registry') or []
    hits = [x for x in reg if q.lower() in (str(x.get('sku','')) + ' ' + str(x.get('title',''))).lower()]
    out = {'query': q, 'matched_total': len(hits), 'matches': hits[:15]}
    if hits:
        sku0 = hits[0].get('sku', 'DD-LINTER-149')
        out['empirical_odds'] = EMPIRICAL_ODDS
        out['executive_pcard_memo'] = EXEC_PCARD_MEMO
        out['checkout_149_url'] = f'https://determinationdata.com/checkout/mor?sku={sku0}&card_usd=149&rail=card&ref=gh_cli_hit'
        out['checkout_1980_url'] = f'https://determinationdata.com/checkout/mor?sku={sku0}&rail=card&ref=gh_cli_hit'
    else:
        out['safe_harbor_attestation_offer'] = SAFE_HARBOR_OFFER
    return out
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('query', nargs='?', default='')
    ns = ap.parse_args()
    print(json.dumps(query_catalog(ns.query), indent=2, ensure_ascii=False))
