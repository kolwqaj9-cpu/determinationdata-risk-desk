#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""strata-linter MCP server (stdio JSON-RPC 2.0). Tools:
  screen_supplier_list(names: string[]) -> local hash screen, 1 free decrypted hit, N-1 sealed with $149 checkout URL
  claim_paid_keys(batch_lock_id: string) -> unlock remaining records after payment
  linter_manifest() -> public shard/crypto manifest
Zero upload: only SHA-256 hash prefixes and hit hashes ever leave the process."""
from __future__ import annotations
import json, sys
import linter_cli as C

try:  # free-tier statutory public metadata preview (shared with determinationdata-risk-desk)
    from determinationdata_risk_desk.free_metadata import summarize_free_metadata as _summarize_free_metadata
except Exception:  # pragma: no cover - linter can still run standalone
    def _summarize_free_metadata(hit_count, matched_rows=None, max_examples=10):
        return {"hit_count": int(hit_count)}

TOOLS = [
    {"name": "screen_supplier_list", "title": "Zero-upload supplier screening",
     "description": "Zero-upload supplier screening: hash names locally on-device, fetch hash-prefix shards, return the HIT count, 1 free decrypted official hit, a $149 checkout link for the remaining sealed hits and free-tier statutory public metadata (jurisdictions, risk categories, record year range, 10 plaintext non-natural-person examples).",
     "annotations": {"title": "Zero-upload supplier screening", "readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
     "inputSchema": {"type": "object", "properties": {
         "names": {"type": "array", "minItems": 1, "maxItems": 500, "items": {"type": "string", "minLength": 3, "description": "One supplier / organisation legal name (>= 3 characters) to hash and screen locally."},
                   "description": "Array of supplier organisation names to screen; names are hashed to SHA-256 prefixes locally and the raw list never leaves the process."}},
         "required": ["names"]}},
    {"name": "claim_paid_keys", "title": "Claim paid decryption keys",
     "description": "After $149 payment, fetch per-record decryption keys for the remaining sealed hits of a batch_lock_id returned by screen_supplier_list.",
     "annotations": {"title": "Claim paid decryption keys", "readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
     "inputSchema": {"type": "object", "properties": {
         "batch_lock_id": {"type": "string", "minLength": 8, "description": "32-hex batch lock identifier returned by screen_supplier_list for the paid batch."}},
         "required": ["batch_lock_id"]}},
    {"name": "linter_manifest", "title": "Linter public manifest",
     "description": "Return the public linter manifest (shard count, crypto policy, hash policy) used by the zero-upload supplier screening tools.",
     "annotations": {"title": "Linter public manifest", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
     "inputSchema": {"type": "object", "properties": {}}},
]


def call_tool(name, args):
    if name == 'linter_manifest':
        return C.http_json(C.DEFAULT_SHARDS + '/index_manifest.json')
    if name == 'screen_supplier_list':
        names = [str(x) for x in (args.get('names') or []) if len(str(x).strip()) >= 3]
        hashes = {}
        for n in names:
            hashes.setdefault(C.h20(n), []).append(n)
        hits, entries = [], {}
        for h in hashes:
            e = (C.fetch_shard(C.DEFAULT_SHARDS, h[:2]).get('entries') or {}).get(h)
            if e:
                hits.append(h); entries[h] = e
        if not hits:
            return {'screened': len(names), 'hits': 0, 'raw_list_uploaded': False}
        hits.sort()
        import hashlib
        bid = hashlib.sha256(','.join(hits).encode()).hexdigest()[:32]
        nonce = C.pow_nonce(bid)
        j = C.http_json(f'{C.DEFAULT_API}/api/linter/lock-and-reveal-first', {'batch_lock_id': bid, 'hits': hits, 'nonce': str(nonce)})
        first = C.decrypt_record(hits[0], j['revealed']['record_key_hex'], entries[hits[0]])
        return {'screened': len(names), 'hits': len(hits), 'hit_count': len(hits), 'batch_lock_id': bid, 'sealed_count': j['sealed_count'],
                'first_free_hit': {'hash': hits[0], 'record': first}, 'checkout_url': j['checkout_url'], 'raw_list_uploaded': False,
                'free_statutory_metadata': _summarize_free_metadata(len(hits))}
    if name == 'claim_paid_keys':
        j = C.http_json(f'{C.DEFAULT_API}/api/linter/claim-paid-keys?batch_lock_id={args.get("batch_lock_id","")}')
        return {'batch_lock_id': j['batch_lock_id'], 'status': j['status'], 'unlocked_count': j['unlocked_count'], 'keys': j['keys']}
    raise ValueError('unknown tool ' + str(name))


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        mid = req.get('id')
        method = req.get('method')
        if method == 'initialize':
            res = {'protocolVersion': '2024-11-05', 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'strata-linter', 'version': '3.0.0'}}
        elif method == 'tools/list':
            res = {'tools': TOOLS}
        elif method == 'tools/call':
            pr = req.get('params') or {}
            try:
                out = call_tool(pr.get('name'), pr.get('arguments') or {})
                res = {'content': [{'type': 'text', 'text': json.dumps(out, ensure_ascii=False)}], 'isError': False}
            except Exception as e:
                res = {'content': [{'type': 'text', 'text': 'ERROR: ' + str(e)[:300]}], 'isError': True}
        elif method and method.startswith('notifications/'):
            continue
        else:
            res = {}
        sys.stdout.write(json.dumps({'jsonrpc': '2.0', 'id': mid, 'result': res}, ensure_ascii=False) + '\n')
        sys.stdout.flush()


if __name__ == '__main__':
    main()
