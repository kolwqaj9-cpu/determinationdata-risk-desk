// mor_unlock_worker.js — reference Cloudflare Worker for $149 seat checkout + atomic D1 activation.
// Deploy with: wrangler deploy (needs wrangler login + D1 binding DB). Kept in-repo as deployable source.
// Checkout: GET /checkout/seat?sku=DD-VAULT-SEAT-149&batch_lock_id=<batch_id>  -> creates pending order carrying batch_lock_id
// Webhook : POST /api/mor/webhook  -> HMAC-SHA256 verify(rawBody, env.MOR_WEBHOOK_SECRET) then atomic D1 unlock.
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (u.pathname === '/checkout/seat') {
      const sku = u.searchParams.get('sku') || 'DD-VAULT-SEAT-149';
      const lock = u.searchParams.get('batch_lock_id') || '';
      if (!lock) return Response.json({ error: 'batch_lock_id required' }, { status: 400 });
      // passthrough: batch_lock_id travels with the payment session (custom field / metadata)
      const orderId = 'ORD-' + crypto.randomUUID().slice(0, 18);
      await env.DB.prepare("INSERT INTO vault_seat_orders (order_id,batch_id,seat_no,sku,price_cents,status,buyer_ref,created_at) VALUES (?,?,0,?,?,'PENDING_PAYMENT',?,datetime('now'))")
        .bind(orderId, lock, sku, 14900, 'pending:' + orderId).run();
      return Response.json({ order_id: orderId, sku, batch_lock_id: lock, amount_cents: 14900, pay_url: 'https://determinationdata.com/checkout/mor?sku=' + sku + '&batch_lock_id=' + lock });
    }
    if (u.pathname === '/api/mor/webhook' && req.method === 'POST') {
      const raw = await req.text();
      const sig = req.headers.get('x-mor-signature') || '';
      const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.MOR_WEBHOOK_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['verify']);
      const mac = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(raw));
      const hex = [...new Uint8Array(mac)].map(b => b.toString(16).padStart(2, '0')).join('');
      if (sig !== hex) return Response.json({ error: 'bad_signature' }, { status: 401 });
      const ev = JSON.parse(raw);
      if (ev.status !== 'paid') return Response.json({ ok: true, ignored: ev.status });
      // atomic seat activation: one conditional UPDATE per paid batch lock
      const r = await env.DB.prepare("UPDATE vault_batches SET seats_sold = seats_sold + 1 WHERE batch_id=? AND status='ACTIVE' AND seats_sold < seats_total RETURNING seats_sold")
        .bind(ev.batch_lock_id).first();
      if (!r) return Response.json({ ok: false, reason: 'SOLD_OUT_OR_CLOSED' }, { status: 409 });
      await env.DB.prepare("UPDATE vault_seat_orders SET status='PAID_ACTIVATED', seat_no=?, activated_at=datetime('now') WHERE buyer_ref=?")
        .bind(r.seats_sold, 'pending:' + ev.order_id).run();
      return Response.json({ ok: true, batch_lock_id: ev.batch_lock_id, seat_no: r.seats_sold });
    }
    return new Response('Strata vault worker', { status: 200 });
  }
};
