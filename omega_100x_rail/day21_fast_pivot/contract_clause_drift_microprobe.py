#!/usr/bin/env python3
"""Standalone Orthogonal Micro-Probe: Contract / Policy Clause Obligation-Escalation Diff (0 Registry, 0 PII)."""
import re, sys

MODAL_RANK = {'MAY': 1, 'SHOULD': 2, 'REASONABLE EFFORTS': 2, 'SHALL': 4, 'MUST': 4, 'AUTOMATICALLY': 5}

def diff_obligation_drift(old_txt: str, new_txt: str) -> dict:
    old_u, new_u = old_txt.upper(), new_txt.upper()
    old_toks = set(re.findall(r'[A-Z0-9]+', old_u))
    new_toks = set(re.findall(r'[A-Z0-9]+', new_u))
    jaccard_drift = round(1.0 - len(old_toks & new_toks) / max(1, len(old_toks | new_toks)), 4)
    old_max = max((v for k, v in MODAL_RANK.items() if k in old_u), default=0)
    new_max = max((v for k, v in MODAL_RANK.items() if k in new_u), default=0)
    return {'lexical_drift': jaccard_drift, 'obligation_escalated': new_max > old_max, 'old_rank': old_max, 'new_rank': new_max}

if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'Vendor should use reasonable efforts to notify within 30 days.'
    b = sys.argv[2] if len(sys.argv) > 2 else 'Vendor must automatically notify within 5 business days.'
    print(diff_obligation_drift(a, b))
