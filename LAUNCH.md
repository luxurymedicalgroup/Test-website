# Go-live checklist

The preview stays hidden from Google until launch. On launch day:

1. **Turn indexing on.** Build with `python3 _build/build.py _build/designs OUT_DIR --production`.
   That switches every page to `index, follow` (the dosing calculator stays noindex), writes the real
   `robots.txt` with the sitemap, removes the preview banner, and writes the 301 redirects below.
2. **Redirects from the old site** (written automatically in production builds):
   - `vercel.json` for Vercel and `_redirects` for Netlify or Cloudflare Pages (real 301s).
   - Instant-redirect HTML files at each old URL for GitHub Pages, which cannot send 301s.
   - Map: about.html → /about/, calculator.html → /patient-tools/dosing-calculator/, wellness-partner.html → /partners/,
     sema.html and tirze.html → /medical-weight-loss/, reta.html → /learn/retatrutide-fda-approval-status/,
     triple-stack, quad-stack, silver, gold, platinum .html → /memberships-pricing/.
   - Copy these old pages over unchanged so they keep working: booking.html, thank-you.html, privacy.html,
     hipaa.html, jesse.html, karmel.html, sophia.html, Authentic.html, fit-responder.html.
     Fix the missing comma after "karmel-franklin" in booking.html's referral list first.
3. **Forms.** Consultation, partner, guide and newsletter forms post to Formspree (form mzddpykw).
   Send one real test of each and confirm it arrives. Add luxurymedicalgroup.com to the Formspree form's allowed domains if restricted.
4. **Meta Pixel, Conversions API and Google Analytics.** Follow `server/meta-capi/README.md`. The Google tag (G-SNLV2G5QJD) turns on by itself once the site is on luxurymedicalgroup.com.
5. **Search Console.** Verify the domain, submit `/sitemap.xml`, and watch the Coverage report for the first two weeks.
