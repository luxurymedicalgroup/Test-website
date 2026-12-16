# Meta Pixel + Conversions API: go-live checklist

Pixel ID: 1733428704971975. Everything below is OFF until the new site is live on luxurymedicalgroup.com.

## 1. Website (this repo)
- `assets/js/lmg-meta.js` loads on every page and only sends to Meta on luxurymedicalgroup.com.
  Elsewhere it logs to the browser console and `window.__lmgMetaLog`.
- PageView: every page. ViewContent: home, service pages, memberships, first responders, dosing calculator.
- AddToCart: clicks on consultation buttons and on the dosing calculator.
- Lead: the consultation form (`form[data-meta-lead]`). When the form is connected for real, after a
  successful submit run: `form.dispatchEvent(new CustomEvent('lmg:form-success', {bubbles: true}))`.
  The browser posts the server copy to `https://luxury-booking-api.vercel.app/api/meta-capi`.

## 2. Booking API (Vercel project luxury-booking-api)
Files are in `booking-api/` here, and as a full project zip in the project files.
- `lib/meta-capi.js`: shared helper. Hashes email, phone and names with SHA-256, adds IP and user agent.
- `api/meta-capi.js`: relay for the website Lead event (only accepts requests from luxurymedicalgroup.com).
- `api/submit-booking.js`: after Boulevard checkout succeeds, sends Schedule to Meta server side.
  It never blocks or fails a booking if Meta is down.

Vercel > Settings > Environment Variables:
- `META_CAPI_TOKEN`: the token from Meta. Never put it in code or git.
- `META_CAPI_ENABLED`: set to `true` on launch day. Until then nothing is sent.
- Optional: `META_TEST_EVENT_CODE` while testing in Events Manager > Test events (remove after).

## 3. booking.html (when it moves to the new site)
Load the script in `<head>`: `<script src="/assets/js/lmg-meta.js" defer></script>`

In the time-slot click handler, after `bookingSession.bookableTimeId = time.id;` add:
```js
window.LMGMeta && LMGMeta.initiateCheckout();
```
Before building `payload` in the submit handler add:
```js
const metaEventId = window.LMGMeta ? LMGMeta.scheduleId() : undefined;
const metaCookies = window.LMGMeta ? LMGMeta.cookies() : {};
```
and add to `payload`: `metaEventId, fbp: metaCookies.fbp, fbc: metaCookies.fbc, eventSourceUrl: metaCookies.eventSourceUrl,`

After the success check (right after the `throw new Error(boulevardMessage)` block) add:
```js
window.LMGMeta && LMGMeta.scheduleConfirmed(metaEventId);
```
Browser and server Schedule share the same event_id, so Meta counts each booking once.

## 4. Check before launch
In Events Manager > Test events, confirm PageView, ViewContent, AddToCart, Lead, InitiateCheckout and
Schedule arrive, and that Lead and Schedule show as deduplicated.

## Privacy
No health details (treatments, conditions, quiz answers, appointment type) are sent in any event.
Keep it that way.

## Still open
- Purchase: depends on where patients pay.
- The old Pixel 2125100464766664 on the live jesse, karmel, sophia and thank-you pages.
