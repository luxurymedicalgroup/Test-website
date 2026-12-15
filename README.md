# Luxury Medical Group website (preview)

Static site generated from the LMG design canvas. This build is a **preview**: every page is `noindex` and `robots.txt` blocks crawlers, so it won't compete with the live site in Google.

## Pages
| URL | Page |
| --- | --- |
| `/` | Home |
| `/medical-weight-loss/` | Medical weight management |
| `/memberships-pricing/` | Memberships and pricing |
| `/about/` | About, physician and founders |
| `/first-responders/` | First responder program |
| `/locations/` | Colorado cities and all 50 states |
| `/learn/` | Learning center |
| `/learn/retatrutide-fda-approval-status/` | Retatrutide article |
| `/partners/` | Clinic and business partnerships |
| `/patient-tools/dosing-calculator/` | Member dosing calculator (always noindex) |

Also included: `sitemap.xml`, `robots.txt`, `llms.txt`, `404.html`, and JSON-LD schema on every page (MedicalClinic, Physician, Service/Offer, MedicalWebPage, FAQPage, BreadcrumbList).

## Before going live
- Replace photo placeholders and confirm every `[bracketed]` item.
- Connect the booking, partner and newsletter forms (they are display-only in the preview).
- Add the launch video and its transcript.
- Rebuild for production: `python3 _build/build.py _build/designs OUT_DIR --production` (turns indexing on, writes the real robots.txt and sitemap).
- Add 301 redirects from the old URLs (`sema.html`, `tirze.html`, `reta.html`, `triple-stack.html`, `quad-stack.html`, `silver.html`, `gold.html`, `platinum.html`, `calculator.html`, `booking.html`) on the live host.
