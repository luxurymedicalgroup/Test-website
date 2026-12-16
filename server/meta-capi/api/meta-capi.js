// Luxury Medical Group: Meta Conversions API relay (Vercel serverless function, Node 18+).
//
// The browser (assets/js/lmg-meta.js) posts Lead and Schedule events here with the same
// event_id it gave the Pixel, so Meta can deduplicate the two copies.
// This function adds IP and user agent, normalizes and SHA-256 hashes the user data,
// and forwards the event to Meta. The access token never reaches the browser.
//
// Environment variables (set in Vercel > Project > Settings > Environment Variables):
//   META_CAPI_TOKEN      required. The Conversions API access token. Never commit it.
//   META_PIXEL_ID        optional. Defaults to 1733428704971975.
//   META_TEST_EVENT_CODE optional. From Events Manager > Test events, while testing only.
//   META_API_VERSION     optional. Defaults to v26.0.
//
// Health privacy: only the event name, page URL and hashed contact details are sent.
// Never add health details (treatments, conditions, quiz answers) to custom_data.

import crypto from "node:crypto";

const ALLOWED_EVENTS = new Set(["Lead", "Schedule"]);
const ALLOWED_ORIGIN = /^https:\/\/(www\.)?luxurymedicalgroup\.com$/;

const sha256 = (v) => crypto.createHash("sha256").update(v, "utf8").digest("hex");

function norm(kind, value) {
  if (!value || typeof value !== "string") return null;
  let v = value.trim().toLowerCase();
  if (kind === "em") {
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return null;
  } else if (kind === "ph") {
    v = v.replace(/\D/g, "");
    if (v.length === 10) v = "1" + v; // US numbers without country code
    if (v.length < 11) return null;
  } else {
    v = v.replace(/[^\p{L}\p{M}]/gu, ""); // names: letters only, no spaces or punctuation
  }
  return v ? sha256(v) : null;
}

function clientIp(req) {
  const fwd = req.headers["x-forwarded-for"];
  return (fwd ? String(fwd).split(",")[0] : req.socket?.remoteAddress || "").trim() || undefined;
}

export default async function handler(req, res) {
  const origin = req.headers.origin || "";
  if (ALLOWED_ORIGIN.test(origin)) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Vary", "Origin");
    res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  }
  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  if (!ALLOWED_ORIGIN.test(origin)) return res.status(403).json({ error: "Origin not allowed" });

  const token = process.env.META_CAPI_TOKEN;
  if (!token) return res.status(500).json({ error: "META_CAPI_TOKEN is not set" });

  const body = typeof req.body === "string" ? JSON.parse(req.body || "{}") : req.body || {};
  const { event_name, event_id, event_source_url, user = {}, fbp, fbc } = body;
  if (!ALLOWED_EVENTS.has(event_name) || typeof event_id !== "string" || event_id.length > 100) {
    return res.status(400).json({ error: "Invalid event" });
  }

  const user_data = {
    client_ip_address: clientIp(req),
    client_user_agent: req.headers["user-agent"],
  };
  const em = norm("em", user.email);
  const ph = norm("ph", user.phone);
  const fn = norm("fn", user.first_name);
  const ln = norm("ln", user.last_name);
  if (em) user_data.em = [em];
  if (ph) user_data.ph = [ph];
  if (fn) user_data.fn = [fn];
  if (ln) user_data.ln = [ln];
  if (typeof fbp === "string" && fbp.startsWith("fb.")) user_data.fbp = fbp;
  if (typeof fbc === "string" && fbc.startsWith("fb.")) user_data.fbc = fbc;

  const payload = {
    data: [{
      event_name,
      event_id,
      event_time: Math.floor(Date.now() / 1000),
      action_source: "website",
      event_source_url: typeof event_source_url === "string" ? event_source_url.slice(0, 500) : undefined,
      user_data,
    }],
  };
  if (process.env.META_TEST_EVENT_CODE) payload.test_event_code = process.env.META_TEST_EVENT_CODE;

  const pixel = process.env.META_PIXEL_ID || "1733428704971975";
  const version = process.env.META_API_VERSION || "v26.0";
  const r = await fetch(`https://graph.facebook.com/${version}/${pixel}/events?access_token=${encodeURIComponent(token)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const out = await r.json().catch(() => ({}));
  if (!r.ok) {
    console.error("Meta CAPI error", r.status, out?.error?.message);
    return res.status(502).json({ error: "Meta rejected the event" });
  }
  return res.status(200).json({ ok: true, events_received: out.events_received });
}
