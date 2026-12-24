#!/usr/bin/env python3
"""MCP stdio server: screen_supplier_list (local hash shards; buyer list never uploaded)."""
import json, sys, pathlib, hashlib, re
SALT='STRATA_TROJAN_LINTER_V1::'; SH=pathlib.Path(__file__).parent/'shards'
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9]+',' ',str(s or '').upper())).strip()
def h20(s): return hashlib.sha256((SALT+norm(s)).encode()).hexdigest()[:20]
def screen(names):
    out=[]
    for nm in names:
        n=norm(nm)
        if len(n)<4 or n.isdigit(): continue
        h=h20(n); p=SH/f'bucket_{h[:2]}.json'
        if not p.exists(): continue
        e=json.loads(p.read_text(encoding='utf-8')).get('entries',{}).get(h)
        if e: out.append({'submitted_name':n,'hash20':h,**e})
    out.sort(key=lambda x:({'CRITICAL':0,'HIGH':1,'MEDIUM':2}.get(x['s'],9),-int(x.get('o',0))))
    return out
def main():
    for ln in sys.stdin:
        try: req=json.loads(ln)
        except Exception: continue
        m=req.get('method'); i=req.get('id')
        if m=='initialize': res={'protocolVersion':'2024-11-05','serverInfo':{'name':'strata-trojan-linter','version':'2.0.0'},'capabilities':{'tools':{}}}
        elif m=='tools/list': res={'tools':[{'name':'screen_supplier_list','description':'Local zero-upload collision against 256 salted hash-prefix shards. Buyer list is never uploaded.','inputSchema':{'type':'object','properties':{'names':{'type':'array','items':{'type':'string'}}},'required':['names']}}]}
        elif m=='tools/call':
            args=(req.get('params') or {}).get('arguments') or {}; hits=screen(args.get('names') or [])
            res={'content':[{'type':'text','text':json.dumps({'hit_count':len(hits),'hits':hits,'network_calls':0,'buyer_list_uploaded':False},ensure_ascii=False)}]}
        else: continue
        sys.stdout.write(json.dumps({'jsonrpc':'2.0','id':i,'result':res},ensure_ascii=False)+'\n'); sys.stdout.flush()
if __name__=='__main__': main()
