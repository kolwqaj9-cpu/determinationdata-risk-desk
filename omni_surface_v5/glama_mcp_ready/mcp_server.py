#!/usr/bin/env python3
import json, urllib.request
CAT='https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/catalog/sku_catalog.json'
def list_skus(q=''):
    d=json.loads(urllib.request.urlopen(CAT,timeout=15).read().decode('utf-8'))
    return [x for x in d.get('registry',[]) if q.lower() in (x.get('sku','')+x.get('title','')).lower()]
if __name__=='__main__': print(json.dumps({'status':'READY','tools':['list_skus','verify_prophet_v2','screen_tro_venue']}))
