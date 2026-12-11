# ddr-lattice

Hash a U.S. EIN locally and read its row out of the Determination Data lattice.

The identifier never leaves the process: you compute the digest, fetch one static
shard, and look up a 20-character token.

```bash
cargo install ddr-lattice
ddr verify 12-3456789                     # prints the shard that answers it
curl -s https://determinationdata.com/blind-index/verify-index/13.json -o s.json
ddr verify 12-3456789 --shard s.json      # prints the filing state
```

Token rule: `sha256("DDR-PD-2026:" + nine digits)` as hex, first 20 characters,
**lower-case**. Upper-case tokens match nothing. Shard file = those first two
characters, 256 files, static JSON.

A tier is a filing state, not a credit opinion. The dollar figure is not in the
lattice. `[NOT FOR AUDIT SIGN-OFF]` marks every number that is not signed off.
