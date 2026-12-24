# Strata Alpha-Decay Seat Vault (M4 live)

- Live page: https://kolwqaj9-cpu.github.io/determinationdata-risk-desk/vault/index.html
- State feed: https://kolwqaj9-cpu.github.io/determinationdata-risk-desk/vault/vault_state.json
- Ladder: seat 1 = $149, +$100/seat ($249, $349 ...); Buyout & Seal $990 / $1,990; legal window expiry auto-declassifies the batch into the public museum.
- Checkout links carry `batch_lock_id`; `mor_unlock_worker.js` shows the Cloudflare Worker path (HMAC webhook verify + atomic D1 conditional UPDATE).
