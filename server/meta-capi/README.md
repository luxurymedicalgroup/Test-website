# Meta Pixel + Conversions API: go-live checklist

Pixel ID: 1733428704971975

## What is already built into this site
- `assets/js/lmg-meta.js` is loaded on every page. It only sends to Meta on luxurymedicalgroup.com.
  On the test site it logs events to the browser console and `window.__lmgMetaLog` instead.
- PageView: every page. ViewContent: home, service pages, memberships, first responders, dosing calculator.
- AddToCart: clicks on any consultation button and on the dosing calculator (link or Calculate).
- Lead: the consultation form (`form[data-meta-lead]`) fires Lead only after a successful submit.
  When the form is connected to its real destination, call this after the success response:
  `form.dispatchEvent(new CustomEvent('lmg:form-success', {bubbles: true}))`
- Booking page (when it moves over): call `LMGMeta.initiateCheckout()` when a date/time is selected,
  and `LMGMeta.schedule({email, phone, firstName, lastName})` after "Confirm Appointment" succeeds.
- Lead and Schedule go to Meta twice with the same event_id (browser Pixel + server CAPI), so Meta dedupes them.

## Server side (do once, at launch)
1. Copy `api/meta-capi.js` into the existing Vercel project `luxury-booking-api` (folder `api/`).
   The browser posts to `https://luxury-booking-api.vercel.app/api/meta-capi`.
   To use another host, set `window.LMG_CAPI_ENDPOINT` before lmg-meta.js loads.
2. In Vercel > Settings > Environment Variables add `META_CAPI_TOKEN` (the token from Meta). Never put it in page code or git.
3. Optional while testing: `META_TEST_EVENT_CODE` from Events Manager > Test events. Remove it after.
4. Deploy, then check Events Manager > Test events for PageView, ViewContent, AddToCart, Lead and Schedule,
   and confirm Lead and Schedule show as "Deduplicated".

## Privacy
Events carry no health details (no treatments, conditions or quiz answers). Contact details are hashed with SHA-256 on the server before they reach Meta. Keep it that way.

## Still open
- Purchase: depends on where patients pay (Stripe, Boulevard, invoicing). Send Purchase with value and currency from that system.
- The old Pixel 2125100464766664 is on the live site's jesse, karmel, sophia and thank-you pages. Decide whether to keep it.
