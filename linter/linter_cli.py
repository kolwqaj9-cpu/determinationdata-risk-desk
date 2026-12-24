#!/usr/bin/env python3
"""Zero-upload local linter CLI. Usage: python linter_cli.py --shards ./shards names.txt"""
import argparse, hashlib, json, pathlib, re, sys
SALT='STRATA_TROJAN_LINTER_V1::'
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9]+',' ',str(s or '').upper())).strip()
def h20(s): return hashlib.sha256((SALT+norm(s)).encode()).hexdigest()[:20]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--shards', default=str(pathlib.Path(__file__).parent/'shards')); ap.add_argument('file'); a=ap.parse_args()
    names=[x.strip() for x in pathlib.Path(a.file).read_text(encoding='utf-8',errors='ignore').splitlines() if x.strip()]
    sd=pathlib.Path(a.shards); hits=[]
    for nm in names:
        n=norm(nm)
        if len(n)<4 or n.isdigit(): continue
        h=h20(n); p=sd/f'bucket_{h[:2]}.json'
        if not p.exists(): continue
        e=json.loads(p.read_text(encoding='utf-8')).get('entries',{}).get(h)
        if e: hits.append({'submitted_name':n,'hash20':h,**e})
    hits.sort(key=lambda x:({'CRITICAL':0,'HIGH':1,'MEDIUM':2}.get(x['s'],9),-int(x.get('o',0))))
    print(json.dumps({'input_rows':len(names),'hit_count':len(hits),'hits':hits}, ensure_ascii=False, indent=2))
if __name__=='__main__': main()
