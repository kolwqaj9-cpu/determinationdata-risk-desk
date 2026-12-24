#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""strata-linter CLI (v3): zero-upload local hash screening + 1 free decrypted hit + $149 paid unlock.
Usage:
  python linter_cli.py scan companies.txt [--api https://determinationdata.com] [--shards https://.../linter]
  python linter_cli.py claim <batch_lock_id> [--api ...]
Only names are hashed locally; the raw list never leaves the machine."""
from __future__ import annotations
import argparse, base64, hashlib, json, pathlib, re, sys, urllib.request

SALT = 'STRATA_TROJAN_LINTER_V1::'
DEFAULT_SHARDS = 'https://kolwqaj9-cpu.github.io/determinationdata-risk-desk/linter'
DEFAULT_API = 'https://determinationdata.com'


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^A-Z0-9]+', ' ', str(s or '').upper())).strip()


def h20(name):
    return hashlib.sha256((SALT + norm(name)).encode('utf-8')).hexdigest()[:20]


def http_json(url, payload=None, timeout=30):
    h = {'User-Agent': 'strata-linter-cli/3.0', 'Accept': 'application/json'}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode('utf-8')
        h['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


def fetch_shard(base, prefix, cache_dir=None):
    url = f'{base.rstrip("/")}/shards/bucket_{prefix}.json'
    if cache_dir:
        cp = pathlib.Path(cache_dir) / f'bucket_{prefix}.json'
        if cp.exists():
            return json.loads(cp.read_text(encoding='utf-8'))
        d = http_json(url)
        cp.parent.mkdir(parents=True, exist_ok=True)
        cp.write_text(json.dumps(d), encoding='utf-8')
        return d
    return http_json(url)


def decrypt_record(h, key_hex, entry):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    pt = AESGCM(bytes.fromhex(key_hex)).decrypt(base64.b64decode(entry['n']), base64.b64decode(entry['c']), h.encode('utf-8'))
    return json.loads(pt.decode('utf-8'))


def pow_nonce(bid):
    n = 0
    while not hashlib.sha256(f'{bid}:{n}'.encode()).hexdigest().startswith('0000'):
        n += 1
    return n


def cmd_scan(args):
    names = [x.strip() for x in pathlib.Path(args.file).read_text(encoding='utf-8', errors='ignore').splitlines() if len(x.strip()) >= 3]
    hashes = {}
    for n in names:
        hashes.setdefault(h20(n), []).append(n)
    hits, entries = [], {}
    for h in hashes:
        b = fetch_shard(args.shards, h[:2], args.cache)
        e = (b.get('entries') or {}).get(h)
        if e:
            hits.append(h)
            entries[h] = e
    print(json.dumps({'screened_names': len(names), 'unique_hashes': len(hashes), 'hits': len(hits), 'raw_list_uploaded': False}))
    if not hits:
        return 0
    hits.sort()
    bid = hashlib.sha256(','.join(hits).encode()).hexdigest()[:32]
    nonce = pow_nonce(bid)
    j = http_json(f'{args.api}/api/linter/lock-and-reveal-first', {'batch_lock_id': bid, 'hits': hits, 'nonce': str(nonce)})
    first = decrypt_record(hits[0], j['revealed']['record_key_hex'], entries[hits[0]])
    out = {'batch_lock_id': bid, 'hit_count': len(hits), 'sealed_count': j['sealed_count'], 'first_free_hit': {'hash': hits[0], 'record': first},
           'checkout_url': j['checkout_url'], 'claim_url': j['claim_url']}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


def cmd_claim(args):
    j = http_json(f'{args.api}/api/linter/claim-paid-keys?batch_lock_id={args.batch_lock_id}')
    print(json.dumps({'batch_lock_id': j['batch_lock_id'], 'status': j['status'], 'unlocked_count': j['unlocked_count'], 'keys_received': len(j['keys'])}, ensure_ascii=False))
    return 0


def main():
    ap = argparse.ArgumentParser(prog='strata-linter')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('scan'); s.add_argument('file'); s.add_argument('--api', default=DEFAULT_API); s.add_argument('--shards', default=DEFAULT_SHARDS); s.add_argument('--cache', default=''); s.set_defaults(fn=cmd_scan)
    c = sub.add_parser('claim'); c.add_argument('batch_lock_id'); c.add_argument('--api', default=DEFAULT_API); c.set_defaults(fn=cmd_claim)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == '__main__':
    raise SystemExit(main())
