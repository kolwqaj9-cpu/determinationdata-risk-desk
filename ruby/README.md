# ddr-lattice

Hash a U.S. EIN locally and read its row out of the Determination Data lattice.

```bash
gem install ddr-lattice
ddr verify 12-3456789
curl -s https://determinationdata.com/blind-index/verify-index/13.json -o s.json
ddr verify 12-3456789 --shard s.json
```

Token rule: `sha256("DDR-PD-2026:" + nine digits)` as hex, first 20 characters,
lower-case. A tier is a filing state, not a credit opinion.
`[NOT FOR AUDIT SIGN-OFF]` marks every number that is not signed off.
