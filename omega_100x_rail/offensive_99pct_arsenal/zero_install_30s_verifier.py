#!/usr/bin/env python3
"""30-Second Zero-Install Local OMGBLM57 Blind Verifier & CI Pre-Commit Hook (Zero Data Uploaded)."""
import hashlib, struct, sys, urllib.request

SALT = 'OMEGA_WB_1464DA56_T0_REDFLAG_SALT_V1|'
DEFAULT_BLOOM_URL = 'https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/public_hooks/v_wolf_op1_bid_protest_10day_sniper__gold/v_wolf_op1_bid_protest_10day_sniper__gold.bloom'

def check_entity_blind(bloom_bytes: bytes, token: str) -> bool:
    magic, m_bytes, k_hash, ver = struct.unpack('>8sIHH', bloom_bytes[:16])
    assert magic == b'OMGBLM57' and len(bloom_bytes) == 8208, 'Invalid OMGBLM57 frame'
    d = hashlib.sha256((SALT + token.strip().upper()).encode('utf-8')).digest()
    h1, h2 = struct.unpack('>QQ', d[:16])
    step, m_bits = (h2 | 1), m_bytes * 8
    for i in range(k_hash):
        bit = ((h1 + i * step) & ((1 << 64) - 1)) % m_bits
        if not (bloom_bytes[16 + (bit >> 3)] & (1 << (bit & 7))):
            return False
    return True

if __name__ == '__main__':
    tok = sys.argv[1] if len(sys.argv) > 1 else 'UEI:SAMPLE_CLEAN_CHECK'
    raw = urllib.request.urlopen(DEFAULT_BLOOM_URL, timeout=10).read()
    hit = check_entity_blind(raw, tok)
    print({'queried_locally_zero_upload': True, 'bloom_sha256': hashlib.sha256(raw).hexdigest()[:16], 'hit': hit,
           'unlock_402_dossier': 'https://determinationdata.com/checkout/mor?sku=v_wolf_op1_bid_protest_10day_sniper__gold&ref=cli_hook'})
