# OSEID v1.0 — Open Statutory Entity Crosswalk Lite (MIT Public Utility Standard)

- **Global Corporate Primary-Key Coverage**: **`2,827,312`** named commercial corporate stem & global LEI nodes (`4,786,568` total multi-drive statutory corporate UIDs indexed; **`161,654`** multi-department intersection nodes flagged by Bit 7).
- **Zero Sensitive Dollar Details / Zero PII**: Exposes strictly deterministic zero-knowledge `OSEID-v1-<20HEX>` identifiers + 8-bit Cross-Registry Presence Bitmasks (`1=Tax`, `2=Env/Safety`, `4=Customs/Sovereign`, `8=FedContract/Audit`, `16=ParentTree`, `32=Benefit/Gatekeeper`, `64=UCC/Franchise`, `128=MultiDomainAlert`).
- **Embedded Machine Routing**: Risk scripts and AI Agents freely align cross-department records via `oseid_resolver.py`; whenever `presence_bitmask & 128 != 0`, embedded M2M metadata routes the agent to `https://determinationdata.com/api/v1/m2m/verify?oseid=<OSEID>` (`HTTP 402` metered unlock) for full 9-dimension statutory evidence.
