/*
 * Luxury Medical Group: Google tag (GA4) + Meta Pixel browser events, with Conversions API (CAPI) handoff.
 *
 * - Loads the real Pixel only on luxurymedicalgroup.com. Everywhere else (preview, local)
 *   events are logged to the console and to window.__lmgMetaLog so they can be tested
 *   without sending anything to Meta.
 * - Health privacy: no event carries health details (quiz answers, treatments, conditions).
 *   Events only carry the standard event name, page URL and an event_id.
 * - Lead and Schedule are also sent to the server (CAPI endpoint) with the same event_id so
 *   Meta can deduplicate the browser and server copies. The CAPI token lives only on the server.
 *
 * Public API (window.LMGMeta):
 *   LMGMeta.lead({email, phone, firstName, lastName})      call after a form submits successfully
 *   LMGMeta.initiateCheckout()                               call when a date/time is selected on booking
 *   LMGMeta.scheduleId() / LMGMeta.scheduleConfirmed(id)   booking page, see server/meta-capi/README.md
 *   LMGMeta.track(name, params)                              any other standard event
 * Forms can instead dispatch:  form.dispatchEvent(new CustomEvent('lmg:form-success', {bubbles:true}))
 * on a <form data-meta-lead> and the user fields are read from the form.
 */
(function () {
  var PIXEL_ID = '1733428704971975';
  var CAPI_ENDPOINT = window.LMG_CAPI_ENDPOINT || 'https://luxury-booking-api.vercel.app/api/meta-capi';
  var host = location.hostname.toLowerCase();
  var LIVE = /(^|\.)luxurymedicalgroup\.com$/.test(host);
  var log = (window.__lmgMetaLog = window.__lmgMetaLog || []);

  /* Google tag (gtag.js), GA4 property G-SNLV2G5QJD. Live domain only, like the Pixel. */
  var GA_ID = 'G-SNLV2G5QJD';
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  if (LIVE) {
    var g = document.createElement('script'); g.async = true;
    g.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(g);
    window.gtag('js', new Date());
    window.gtag('config', GA_ID);
  }

  if (LIVE) {
    /* Meta Pixel base code */
    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = [];
      t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    window.fbq('init', PIXEL_ID);
  }

  function newId(name) {
    var r = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : (Date.now().toString(36) + Math.random().toString(36).slice(2));
    return name.toLowerCase() + '.' + r;
  }

  function track(name, params, eventId) {
    var opts = eventId ? { eventID: eventId } : undefined;
    log.push({ event: name, params: params || {}, eventID: eventId || null, live: LIVE });
    if (LIVE && window.fbq) {
      opts ? window.fbq('track', name, params || {}, opts) : window.fbq('track', name, params || {});
    } else if (window.console) {
      console.info('[LMG Meta preview, not sent]', name, params || {}, eventId || '');
    }
  }

  function cookie(n) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + n + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }

  function fbc() {
    var c = cookie('_fbc');
    if (c) return c;
    var id = new URLSearchParams(location.search).get('fbclid');
    return id ? 'fb.1.' + Date.now() + '.' + id : '';
  }

  /* Browser event + matching server event with the same event_id. User data is sent raw over
     HTTPS to our own endpoint, which normalizes and SHA-256 hashes it before it goes to Meta. */
  function serverEvent(name, user) {
    var id = newId(name);
    track(name, {}, id);
    var body = {
      event_name: name,
      event_id: id,
      event_source_url: location.href.split('#')[0],
      user: {
        email: (user && user.email) || '',
        phone: (user && user.phone) || '',
        first_name: (user && user.firstName) || '',
        last_name: (user && user.lastName) || ''
      },
      fbp: cookie('_fbp'),
      fbc: fbc()
    };
    log.push({ capi: body, live: LIVE });
    if (!LIVE) return id;
    try {
      fetch(CAPI_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), keepalive: true, mode: 'cors' }).catch(function () {});
    } catch (e) {}
    return id;
  }

  function userFromForm(form) {
    function val(sel) { var el = form.querySelector(sel); return el ? (el.value || '').trim() : ''; }
    var first = val('[name="first_name"],[name="firstName"],[autocomplete="given-name"]');
    var last = val('[name="last_name"],[name="lastName"],[autocomplete="family-name"]');
    var full = val('[name="name"],[autocomplete="name"]');
    if (!first && full) { var parts = full.split(/\s+/); first = parts.shift() || ''; last = last || parts.join(' '); }
    return { email: val('input[type="email"],[name="email"]'), phone: val('input[type="tel"],[name="phone"]'), firstName: first, lastName: last };
  }

  window.LMGMeta = {
    live: LIVE,
    track: function (name, params) { track(name, params); },
    lead: function (user) { if (LIVE) window.gtag('event', 'generate_lead'); return serverEvent('Lead', user); },
    initiateCheckout: function () { track('InitiateCheckout'); },
    /* Schedule: the server copy is sent by the booking API (submit-booking) after Boulevard
       confirms, using this same id. Call before submitting, pass the returned id as metaEventId
       along with LMGMeta.cookies(), then call LMGMeta.scheduleConfirmed(id) when it succeeds. */
    scheduleId: function () { return newId('Schedule'); },
    scheduleConfirmed: function (id) { track('Schedule', {}, id); },
    cookies: function () { return { fbp: cookie('_fbp'), fbc: fbc(), eventSourceUrl: location.href.split('#')[0] }; }
  };

  /* PageView: every page */
  track('PageView');

  /* ViewContent: homepage, service pages, dosing calculator */
  var path = location.pathname.replace(/index\.html$/, '');
  var VIEW = /^\/(|medical-weight-loss\/|injury-recovery\/|performance\/|memberships-pricing\/|first-responders\/|patient-tools\/dosing-calculator\/|calculator\.html)$/;
  if (VIEW.test(path)) track('ViewContent');

  /* AddToCart: clicks on consultation buttons and on the dosing calculator */
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('a,button');
    if (!el) return;
    var text = (el.textContent || '').toLowerCase();
    var href = (el.getAttribute('href') || '').toLowerCase();
    var consult = /consultation|book your|booking/.test(text) || /#book\b|booking\.html/.test(href);
    var calc = /dosing-calculator|calculator\.html/.test(href) || el.id === 'calc-go';
    if (consult || calc) track('AddToCart');
  }, true);

  /* Lead: fired only when a form reports a successful submit */
  document.addEventListener('lmg:form-success', function (e) {
    var form = e.target;
    if (form && form.matches && form.matches('form[data-meta-lead]')) { if (LIVE) window.gtag('event', 'generate_lead'); serverEvent('Lead', userFromForm(form)); }
  });
})();
