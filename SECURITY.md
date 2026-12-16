# Security policy — Determination Data Risk Desk

This repository hosts public, entity-level statutory data tooling. It should never contain credentials, bank
instructions, personal data or live client identifiers.

## Reporting

- **Security or data-exposure report:** email `records@determinationdata.com` with the subject prefix `[SECURITY]`.
  We aim to acknowledge within 2 business days and to close verified issues within 14 days.
- **Data dispute / correction request:** https://determinationdata.com/dispute.html
- **Machine-readable disclosure:** https://determinationdata.com/.well-known/security.txt

## Scope

In scope: this repository (source, notebooks, prompts, packaging metadata), the public websites
`determinationdata.com` and `desk.determinationdata.com`.

Out of scope: third-party mirrors, registries and aggregators that copy this repository.

## Secrets handling

No API keys, tokens, passwords, TOTP seeds or bank details are accepted in commits, issues, notebooks or
workflow runs. If a secret is committed by mistake it is rotated first and removed from history second.

## Supported versions

The latest minor release line (`v0.3.x`) receives fixes. Older tags are retained for citation only.
