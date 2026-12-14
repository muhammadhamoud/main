# ROInsight marketing site

The public website at **roinsight.com**. It presents the product, shows the reports and collects leads (demo requests and contact messages) and job applications. The product itself is the portal at **app.roinsight.com** (`django/bi`). This site has no accounts, API or payments.

Django 5.2, server-rendered, Tailwind v4. English at `/` and Arabic (RTL) at `/ar/`. French is switched off for now (since 2026-12-09): `/fr/...` redirects (301) to the English page, and the French translations (`locale/fr`) and content (`content/*/fr`) are kept for when it returns (see the comment at `LANGUAGES` in `config/settings/base.py`). The only JavaScript is `static/js/site.js` (no libraries), plus `static/js/analytics.js` when GA4 or Clarity is set (section 5a).

## 1. Setup

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py seed_site          # categories, author, FAQs, then import_content
.venv\Scripts\python manage.py createsuperuser
.venv\Scripts\python manage.py runserver 8010
```

`manage.py` uses `config.settings.dev` by default; `wsgi.py`, `passenger_wsgi.py` and `serve.py` use `config.settings.prod`. Settings come from `.env` (see `.env.example`). SQLite at `var/site.sqlite3` unless `DB_ENGINE` is set.

## 2. Commands

| Command | What it does |
|---|---|
| `python manage.py seed_site` | Creates blog categories (EN/AR/FR names), the `roinsight-team` author, the pricing plans (Starter, Essentials, Enterprise) and the FAQs from `apps/web/faq_content.py`, then runs `import_content`. Safe to re-run: existing plans and FAQs are left alone. |
| `python manage.py seed_site --refresh-faqs` | Deletes and recreates the FAQs from `faq_content.py`. Overwrites FAQ edits made in the admin. |
| `python manage.py import_content` | Imports `content/blog/<lang>/*.md` and `content/pages/<lang>/*.md`. Idempotent: a file is only re-imported when its hash changes. |
| `python manage.py test` | 61 tests (plus: careers pages, private résumé storage and staff-only download, bad files refused, Turnstile check, team/offices/partners hidden when empty, legal pages filled from Site settings, /fr/ redirect) (page titles unique and short enough in every language, every guide title 60 characters or less in EN/AR/FR; canonical and hreflang agree on English-only pages; empty categories noindex; HTML gzipped; every report has a complete guide and an animated preview, and every guide page renders): every page in every language (including each feature, solution and report-area page), unknown slugs 404, pricing plans, FAQ language rules, sitemap, no "Power BI" wording, SEO files, blog rules, lead form and anti-spam. |
| `npm install` then `npm run build:css` | Rebuilds `static/css/site.css` from `assets/site.css`. `npm run dev:css` watches. |
| `python scripts/i18n.py extract` | Collects strings from templates (`{% translate %}`) and Python `_()` into `locale/<lang>/LC_MESSAGES/django.po`. |
| `python scripts/i18n.py missing` / `fill <lang> <file.json>` / `compile` | Lists untranslated strings, fills them from a JSON map, writes the `.mo` files. No gettext install needed. |

## 3. Pages and URLs

| URL | Page |
|---|---|
| `/` | Home: hero, "works with" strip, positioning band, product tour (lazy-loaded tabs), report carousel, AI forecast, connected in one day, pricing teaser, blog, FAQ |
| `/platform/` and `/platform/<slug>/` | Platform overview and one page per feature: `dashboard`, `insights`, `bi-reporting`, `ai-forecasting`, `code-mappings`, `data-health`, `users-access` (copy in `apps/web/copy.py`). `/platform/insights/` lists the 13 questions the portal's recommendation rules answer every morning (`copy.INSIGHT_QUESTIONS`, one per rule in django/bi `apps/recommendations/engine.py`: keep them in step) and presents AI Insights as in development |
| `/reports/` and `/reports/<slug>/` | Full catalogue (143 reports in 27 areas, search and team filter) and one page per report area, with generated FAQs (`apps/web/catalog.py`) |
| `/reports/<area>/<report>/` | A guide for every report (143), with an animated preview (`guides/preview.py`: chart kind per report in `SPEC`): overview, questions it answers, what is on it, measures explained, how to read it, what to do next, who uses it, data needed, related reports, FAQ. Content in `apps/web/guides/` (English; AR/FR pages show it in English with the canonical on the English URL) |
| `/solutions/` and `/solutions/<slug>/` | `hotels`, `hotel-groups`, `owners`, `restaurants` |
| `/integrations/`, `/pricing/`, `/data-we-collect/`, `/about/`, `/security/` | Other product pages. Every page has its own FAQ set |
| `/demo/`, `/contact/`, `/thanks/` | Lead forms (Cloudflare Turnstile when the keys are set). Contact also lists the offices |
| `/careers/`, `/careers/<slug>/`, `/careers/thanks/` | Open positions from the admin, one page per role (with `JobPosting` JSON-LD), and an application form with résumé upload. With no open role the page says so and keeps the open application form |
| `/blog/`, `/blog/category/<slug>/`, `/blog/<slug>/`, `/blog/<slug>.md`, `/blog/feed/` | Blog, raw Markdown, RSS |
| `/legal/<slug>/` | Markdown pages from `content/pages/en/`: `privacy` (UAE PDPL and GDPR/UK GDPR, legal bases, transfers, rights, job applicants), `cookies`, `terms` (UAE law, Dubai courts), `modern-slavery`, `accessibility`, `company`. Company details are written as `[[legal_name]]`, `[[address]]`, `[[registration]]`, `[[contact_email]]`, `[[sales_email]]`, `[[careers_email]]`, `[[phone]]` and filled from Site settings when the page is shown (a dash while empty) |
| `/sitemap.xml`, `/robots.txt`, `/llms.txt`, `/llms-full.txt`, `/.well-known/security.txt`, `/site.webmanifest`, `/healthz` | Machine files (not language-prefixed) |
| `/manage/` | Admin (`ADMIN_PATH`) |

Light and dark themes: the toggle in the header stores the choice in `localStorage`; without a choice the site follows the system setting. Product pictures (`.frame`) always stay light.

Product pictures are HTML/SVG drawn in the portal's style with **fictional data** (`apps/web/demo_data.py`, `templates/visuals/`). No real hotel data is shown anywhere on the site.

## 4. Managing content

Everything is managed in the admin at `/manage/`:

| Admin section | Use |
|---|---|
| Site settings | Company details (address, registration) and social links shown in the footer, announcement bar (per language), default OG image, search-console verification codes, Plausible domain (the `.env` values in section 5a win over these) |
| Team members | Name, role, short bio, photo (initials when empty), LinkedIn and e-mail (each hidden when empty). The team section on /about/ only appears when at least one member is active |
| Offices | City, country, address, phone, e-mail, map link, headquarters flag. Shown on /about/ and /contact/ when at least one is active, and as `location` in the Organization JSON-LD on /about/ |
| Partners | Name, group (Systems, Booking engines, Solutions, Hotels), logo and website. The partners section on /about/ shows only groups with an active partner and hides itself when there are none. A partner without a website is shown without a link |
| Job openings | Title, department, office (empty = remote), type, workplace, summary, description (Markdown), open flag, closing date. A role shows while it is open and its closing date has not passed |
| Applications | Read-only applications with status and notes. The résumé downloads from the application page (staff only); it is stored in `PRIVATE_MEDIA_ROOT` (`var/private` by default), never under `/media/`, and deleted with the application. Keep them 12 months at most (privacy policy) |
| Plans | Create any number of plans. **Fixed price**: set the price, currency, period, unit ("per property", "per room") and optionally "Starting at"; leave the price empty and the card shows no price yet. **Custom quote** (Enterprise only): no price, the card shows the price note ("Talk to us"). Also tagline, features (one per line), button, Arabic and French fields, order, active, highlighted |
| Posts | Write or edit posts, publish/unpublish, schedule (`published_at` in the future), feature, noindex, preview drafts |
| Posts → Import Markdown | Upload one or more `.md` files (for example drafted with AI and reviewed) |
| Categories, Authors | Blog taxonomy |
| FAQs | Per page and language. No English fallback: an Arabic or French page with no FAQs in its language shows none |
| Pages | Legal pages in Markdown |
| SEO overrides | Custom title/description for any path and language |
| Customer logos, Testimonials | Hidden on the site until at least one is added |
| Leads | Demo and contact requests; status actions and CSV export |

### Markdown post format

```markdown
---
title: Like-for-like, done properly
seo_title: Like-for-like hotel comparison   # optional: shorter <title> when the headline is long
slug: like-for-like
description: One sentence for search results and cards.
category: revenue
tags: pace, forecasting
author: roinsight-team
date: 2026-11-20
status: published        # or draft
featured: false
translation_key: like-for-like   # same key links the EN/AR/FR versions
---
## First heading
Body...
```

Put the file in `content/blog/<lang>/` and run `import_content`, or upload it in the admin. Each language version is its own post, linked by `translation_key` (hreflang is added automatically). An English post with no translation is still listed under `/ar/` and `/fr/`, with its canonical pointing to the English URL.

## 5. SEO and AI search

- Canonical, hreflang (with `x-default`), Open Graph and Twitter tags on every page.
- One page per topic with keyword URLs (features, solutions, report areas, integrations, pricing, data), all in the sitemap.
- JSON-LD graph: Organization, WebSite, WebPage, SoftwareApplication (home), an ItemList of SiteNavigationElement (home, a hint for Google sitelinks, which can't be forced), BreadcrumbList, FAQPage, BlogPosting, SoftwareApplication with an Offer per priced plan (pricing), TechArticle (report guides).
- Titles: `<page title> · ROInsight` (home: `ROInsight · <title>`), each with the words people search for, under about 60 characters in every language (tested). A title over 51 characters drops the ` · ROInsight` suffix. Guide titles pick the longest of "<report> report for hotels: how to read it", "<report> report: how to read it", "<report> report for hotels" that fits in 60. A post can set `seo_title` (front matter or admin) when its headline is long: the H1 keeps the headline, the `<title>` and `og:title` use the short one.
- Canonical and hreflang agree. A page that exists only in English (report guides, legal pages without a translation) shows its English text under `/ar/` and `/fr/` with the canonical on the English URL and hreflang for `en` and `x-default` only (`content_langs` in the view). Hreflang pointing at non-canonical URLs is ignored by Google.
- Blog: search results (`?q=`) and empty categories are `noindex` and empty categories are left out of the sitemap; page 2 and later keep their own canonical (`?page=N`) and stay indexable. Category pages are titled "<category> articles for hotel teams" with their own description.
- Descriptions under about 160 characters in every language (French ones were up to 224). An area page adds "N reports, each with a full guide." only when it still fits.
- HTML, XML and text answers are gzipped (`GZipMiddleware` after WhiteNoise): home 199 KB → 27 KB, `/reports/` 305 KB → 37 KB on the wire.
- Sitemap with language alternates, always on `SITE_URL` whatever host served the request.
- `robots.txt` explicitly allows AI crawlers (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot and others) and hides the admin.
- `llms.txt` (summary and links) and `llms-full.txt` (full text of pages and posts) for AI assistants; every post is also served as raw Markdown.

## 5a. Analytics and search-engine verification

Set in `.env` with the same variable names as `marketing/.env`, so the lines can be copied across. Each one empty = left out of the page.

| Variable | What it does |
|---|---|
| `GA4_MEASUREMENT_ID` | Google Analytics 4 (`G-…`). Loaded only after the visitor accepts |
| `CLARITY_PROJECT_ID` | Microsoft Clarity. Loaded only after the visitor accepts |
| `SEARCH_CONSOLE_VERIFICATION` | `<meta name="google-site-verification">`. Wins over Site settings |
| `BING_VERIFICATION` | `<meta name="msvalidate.01">`. Wins over Site settings |
| `PLAUSIBLE_DOMAIN` | Cookie-free Plausible script (no consent needed). Wins over Site settings |
| `ANALYTICS_CONSENT_DAYS` | Ask again after this many days (default 365) |

How it works:

- With `GA4_MEASUREMENT_ID` or `CLARITY_PROJECT_ID` set, every page gets a cookie banner (`partials/consent_banner.html`) and a **Cookie settings** link in the footer. Without them, neither appears.
- Before the visitor chooses, nothing from Google or Microsoft is loaded (no Consent Mode pings either). **Accept** loads `gtag.js` (ad storage denied) and Clarity (`consentv2`, analytics granted). **Reject** loads nothing; rejecting after accepting deletes the `_ga*`, `_clck`, `_clsk` cookies and reloads the page. The choice is kept in localStorage `analytics-consent`.
- Events: call `zyTrack('name', {params})` from a template. Calls wait in `window.zyQ` and are sent to GA4 (`event`) and Clarity (custom event) only after Accept. `/thanks/` sends `generate_lead` with `form: demo|contact`; mark it as a key event in GA4 (Admin > Events).
- The cookie policy and privacy policy list GA4 and Clarity (cookies, retention, processors, legal basis = consent). Run `import_content` after deploying so the pages update.

Set up in the tools (once):

1. GA4: Admin > Data settings > Data retention: **14 months** (the default is 2; the privacy policy says 14).
2. Clarity: Settings > Masking: **Strict**, so typed text is never recorded.
3. After deploying, accept the banner on roinsight.com and check GA4 Realtime and Clarity's live view.

## 6. Leads

The forms save a `Lead` first, then e-mail `LEADS_NOTIFY`. A mail failure never loses the lead. Spam protection: hidden honeypot field, a signed timestamp (submissions faster than 3 s or older than 24 h are dropped), and a per-IP limit (`LEADS_RATE_LIMIT` per hour). On top of these, **Cloudflare Turnstile** (`apps/leads/turnstile.py`) when `TURNSTILE_SITE_KEY` and `TURNSTILE_SECRET_KEY` are set (demo, contact and job application forms):

- Cloudflare's script loads when the visitor first touches a form (`site.js`) and renders a managed widget with `appearance: interaction-only`: most visitors see nothing; a doubtful one gets a "Verify you are human" box above the Send button. The form is sent as soon as a token exists.
- The server sends the token (`cf-turnstile-response`) to Cloudflare's `siteverify` and accepts it only when `success` is true and the token's `action` is the form's (`demo`, `contact`, `apply`). A refused check shows "We could not confirm that you are a person…".
- If Cloudflare can't be reached from the server, the form is accepted (the other checks still apply). If the script can't load in the browser, the form is sent after 8 s without a token and the visitor gets the message.
- Development: Cloudflare's test keys `1x00000000000000000000AA` (site) and `1x0000000000000000000000000000000AA` (secret) always pass; site key `3x00000000000000000000FF` always shows the box.
- Account and widget setup: `marketing/accounts/cloudflare_turnstile.md`. UTM parameters and the page language are recorded.

## 7. Deployment

The server has no npm and no gettext, so **commit the built `static/css/site.css` and the `.mo` files**.

1. `.env` from `.env.example` with a real `SECRET_KEY`, SMTP settings and `LEADS_NOTIFY`.
2. `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py collectstatic --noinput`, `python manage.py seed_site` (first time).
3. Run it:
   - **cPanel:** Python app pointing at `passenger_wsgi.py`; set `SERVE_MEDIA=True` if the web server doesn't serve `media/`. Layout: `~/roinsight.com/passenger_wsgi.py` (a copy of the one in the project) and the project in `~/roinsight.com/main/` with its `.env`. `passenger_wsgi.py` uses `main/` when it exists, otherwise its own folder, and loads `main/.env` before Django starts. The server `.env` needs `DJANGO_SETTINGS_MODULE=config.settings.prod`, because `manage.py` reads `.env` first and otherwise runs `collectstatic` and `migrate` with dev settings (no manifest, then "Missing staticfiles manifest entry"). `STATIC_ROOT` must be a separate folder such as `/home/hamoudsc/roinsight.com/main/staticfiles`, never `main/static` (the source folder).
   - **IIS / Windows:** `python serve.py` (waitress, `PORT` default 8010) behind an IIS reverse proxy.
4. `python manage.py check --deploy` should only warn about HSTS subdomains/preload (left off on purpose, because `app.roinsight.com` is a separate site).

Verified on 2026-12-09 with prod settings: `collectstatic` copied 145 files (405 post-processed, hashed `site.<hash>.css`), `/`, `/ar/`, `/blog/`, `/demo/` return 200 and an unknown page 404.

**MySQL on cPanel:** the database must be utf8mb4, or Arabic can't be stored. Check with `python manage.py mysql_utf8mb4`; convert with `--apply` (after a backup), then `migrate`, `seed_site --fix-arabic` and `import_content`. In phpMyAdmin the same is `ALTER DATABASE CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;` plus `ALTER TABLE <name> CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;` for each table (with `SET FOREIGN_KEY_CHECKS = 0;` around them).

## 8. Roadmap

| Item | Status |
|---|---|
| EN/AR/FR site, blog, leads, SEO/AI files, admin | Done |
| Real customer logos and testimonials | Waiting for approval from customers |
| Legal pages: privacy (UAE PDPL + GDPR), cookies, terms, modern slavery, accessibility, company information | Written 2026-12-09. To do before launch: lawyer review; fill legal name, address and registration in Site settings; decide whether an EU/UK representative (GDPR Art. 27) is needed; Arabic versions |
| Careers, team, offices, partners (admin-managed, hidden while empty) | Done (2026-12-09) |
| Spam check on all forms | Cloudflare Turnstile since 2026-12-13 (replaced reCAPTCHA v3). Create the widget (`marketing/accounts/cloudflare_turnstile.md`) and set `TURNSTILE_SITE_KEY` and `TURNSTILE_SECRET_KEY` on the server to switch it on; then remove the old `RECAPTCHA_*` lines |
| Delete job applications older than 12 months | Manual in the admin today; a scheduled clean-up command is not built |
| French | Switched off 2026-12-09; 54+ strings would need translating to bring it back |
| AI drafting in the admin (generate a post draft from a brief, saved as draft for review) | Not built |
| Separate SEO pages, pricing plans, dark theme, report catalogue, 7 blog posts | Done |
| Report guides for all 143 reports | Done (English) |
| Arabic and French report guides | To do |
| Starter and Essentials prices and social links (legal name, address, phone, support e-mail and trade licence set on 2026-12-14) | Fill in the admin (until then /pricing/ shows no price on those two plans while its FAQ says they have a set price) |
| Contrast and dark-mode pass on pricing and report pages | Done (2026-12-09) |
| Single-blue palette for the site chrome (no gold, amber, teal, purple or brown outside the product pictures) | Done (2026-12-09) |
| Status colours (green/amber/red) inside product pictures and form errors | Kept on purpose; decide whether to make them blue too |
| Per-post blog covers | Done (2026-12-09) |
| Arabic versions of all posts, legal pages and report descriptions | Partly done (one post; report descriptions are English only) |
| Arabic and French FAQs for feature, solution and report-area pages | To do (EN only today). Main SEO gap left: the AR/FR feature pages have 210–280 words |
| SEO audit fixes (canonical/hreflang, titles, descriptions, categories, JSON-LD, gzip) | Done (2026-12-09) |
| Per-post share images (PNG; all posts use `og-default.png`, the drawn covers are SVG and can't be OG images) | To do. The default image is drawn in `scripts/og-default.html`; re-render with `node scripts/render_og.mjs` |
| Brand rename to ROInsight (2026-12-14) | Done in the site. To do on the server: `SITE_URL`, `APP_URL`, `DEFAULT_FROM_EMAIL` and any e-mail settings in `.env` on roinsight.com; the domain, its one mailbox, support@ (the only address the site uses) and a 301 redirect from zyenth.com; Turnstile widget hostnames; Search Console and Bing for the new domain. Decide on a new logo mark: the current mark is a "Z" |
| `Content-Signal` line in `robots.txt` (search / AI answers / AI training) | Decide the policy for AI training |
| Social links and company details (`sameAs`, `legalName` in the JSON-LD) | Fill in the admin |
| Confirm claims: one-day connection, 30-day money back, ML forecast, POS and finance feeds | To do before launch |
| Analytics: GA4 and Microsoft Clarity behind a cookie banner, search-engine verification from `.env` | Done (2026-12-13). Fill the ids in the server `.env` from `marketing/.env`, then set GA4 retention to 14 months and Clarity masking to Strict |
| Arabic cookie and privacy policies | To do (the banner is in Arabic; the policies are English only) |
| Case studies section | Later, once customers agree |

## 9. Changelog

| Date | Change |
|---|---|
| 2026-12-14 | **MySQL and Arabic.** The server's MySQL database was created as latin1, so `migrate` failed with error 1267 "Illegal mix of collations" (a data migration compared stored text with Arabic) and Arabic text saved there could have become "????". New command `python manage.py mysql_utf8mb4 [--apply]` converts the database and every table to utf8mb4 (report only without `--apply`); the same SQL for phpMyAdmin is in section 7. New `seed_site --fix-arabic` reloads Arabic FAQs and category names that hold no Arabic letters (good Arabic text is kept). The MySQL connection now always uses `charset=utf8mb4` and `STRICT_TRANS_TABLES`, so bad text fails instead of being stored as "????". `config/settings/__init__.py` (PyMySQL standing in for mysqlclient) now skips quietly when PyMySQL isn't installed, and `PyMySQL>=1.1` is in `requirements.txt`. 2 new tests, 70 in all (run on SQLite). Not run against a real MySQL server here. |
| 2026-12-14 | **One e-mail address: support@roinsight.com** (owner's decision). The sender (`DEFAULT_FROM_EMAIL`) is now `ROInsight <support@roinsight.com>` (was no-reply@) in `base.py` and `.env.example`, so replies reach a real inbox. Contact, sales and lead notifications were already support@; job application notices use it too because `careers_email` is empty and falls back to the contact e-mail. No other roinsight.com address is left on the site. 68 tests. |
| 2026-12-14 | **sales@roinsight.com replaced by support@roinsight.com** (owner's decision): new default for Site settings `sales_email`, and migration `web 0016` switches it where it still holds sales@. Demo and contact notifications now go to support@ (recipients are de-duplicated with `LEADS_NOTIFY`); `llms.txt` and the JSON-LD sales contact point use it too. The footer's Contact us column hides the sales address when it is the same as the main e-mail, so support@ shows once. 68 tests. |
| 2026-12-14 | Trade licence (owner's decision): Site settings `registration` is **Trade licence No. 1208878** (new default; migration `web 0015` fills it where empty). Shown in the footer, About and, through `[[registration]]`, the company information and privacy pages. 68 tests. |
| 2026-12-14 | Contact details (owner's decision): main e-mail **support@roinsight.com** (was hello@), phone **+971 50 325 0175**, address **Wasl Port, Jumeirah Street, Dubai, United Arab Emirates**. New Site settings defaults, and migration `web 0014` switches hello@ to support@ and fills phone and address where they are still empty. Shown in the footer, About, contact page (phone is now a `tel:` link there too), the legal pages through `[[contact_email]]`, `[[phone]]` and `[[address]]`, and the 500 page. Organization JSON-LD now has `email`, `telephone`, `address` and a customer-support `contactPoint`. 1 new test, 68 in all. |
| 2026-12-14 | **Legal name ROI Technology LLC** (owner's decision): new default for Site settings `legal_name`, and migration `web 0013` fills it where it is still empty (a name typed in the admin is kept). It shows in the footer, the About page, the legal pages (`[[legal_name]]`) and the JSON-LD `legalName`. **Revenue management consultation** (carried over from the old roinsight.com): new section on /about/ (`#consultation`) with four services (revenue strategy review, budget and forecast, revenue meetings, training) and a "Talk to us about consultation" button to /contact/; footer link under Company. Wording to confirm with the owner before launch. 13 Arabic strings (961, 0 missing). Checked in headless Edge (About EN 1440 px, AR 390 px): no JS errors, no sideways scroll. 2 new tests, 67 in all. |
| 2026-12-14 | Development only: fonts are no longer given `?v=<time>` by `apps/web/storage.py`. `site.css` loads them by plain `url()`, so the versioned `<link rel="preload">` pointed at a different URL, went unused ("preloaded but not used" warning) and the font downloaded twice. Production was not affected (hashed names match in both places). Checked in headless Edge: each font requested once on / and /ar/, no preload warnings. 65 tests. |
| 2026-12-14 | Local `DEBUG=False` no longer breaks the styling: dev settings set `WHITENOISE_USE_FINDERS` and `WHITENOISE_AUTOREFRESH`, so `static/` is served straight from the source folder whatever `DEBUG` says (before, WhiteNoise followed `DEBUG` and served only `STATIC_ROOT`, so CSS, images and fonts returned 404). Checked with `DEBUG=False`: `/`, `/ar/`, CSS, favicon and fonts 200, unknown page 404. Production is unchanged (prod settings always run with `DEBUG=False` and serve `collectstatic` output). 70 tests. |
| 2026-12-14 | `passenger_wsgi.py` now sits in the site folder next to `main/` (or in the project itself) and loads `main/.env` before Django; it no longer sets `STATIC_ROOT`, so the website and `collectstatic` use the same folder. `manage.py` reads `.env` first, so `DJANGO_SETTINGS_MODULE` there applies to commands too (the server's `collectstatic` had run with dev settings and written no manifest, so every page failed with "Missing staticfiles manifest entry for 'img/favicon.ico'"). 70 tests. |
| 2026-12-14 | `Permissions-Policy` header no longer lists `interest-cohort` (Google's FLoC opt-out; FLoC is gone and Chrome logged "Unrecognized feature"). Header is now `camera=(), microphone=(), geolocation=()` (`apps/web/middleware.py`). The lead and careers tests now switch Turnstile off themselves, so they pass when a local `.env` has Turnstile keys. 65 tests. |
| 2026-12-14 | **Brand renamed from Zyenth to ROInsight, domain zyenth.com to roinsight.com** (owner's decision). Replaced in every page, template, product picture, JSON-LD (Organization, WebSite, SoftwareApplication), web manifest, `llms.txt`, legal pages, blog posts, FAQs, Arabic and French translations, settings defaults (`SITE_URL`, `APP_URL` app.roinsight.com, `DEFAULT_FROM_EMAIL`, Site settings e-mails), the blog author (`roinsight-team`), the leads CSV name and the Turnstile guide. Stored content follows through migrations `web 0011` (defaults), `careers 0002`, `leads 0005` (consent help text) and `web 0012` (rewrites the name and domain in settings, FAQs, pages, posts, authors and job openings; leads and applications are left as sent). Kept on purpose: earlier migrations, the old SEO audit in `var/zyenth.com-audit/`, older changelog rows and the database name `zyenth_site` in `.env.example`. The brand is 3 letters longer, so page titles now drop "· ROInsight" above 48 characters (was 51) to stay under 60. New share image `static/img/og-default.png` (the old one still said Zyenth, "clear by morning", "Power BI reports" and "Opera hotels"), drawn in `scripts/og-default.html` and rendered with `node scripts/render_og.mjs`. Checked: 0 mentions of Zyenth left in the site or the local database; home in headless Edge at 1440 px EN and 390 px AR, no JS errors, no sideways scroll. 948 Arabic strings, 0 missing. 65 tests. |
| 2026-12-13 | Site check and wording pass. **Check:** 482 pages (every sitemap page in EN and AR plus every internal link) through the test client: 479 return 200, 2 intended redirects (/fr/), 1 intended 404, no broken links, no leaked template tags, one h1 per page; 20 main pages in headless Edge at 1440 and 390 px: no JS errors, no sideways scroll. **No more "morning"** (owner's decision): every time reference is now daily / every day, in page copy, FAQs, report guides, the catalogue, blog posts (EN and the Arabic insights post) and Arabic translations. Home headline "Hospitality performance, clear every day."; dashboard "Your numbers, ready every day."; insights "Know what to act on, every day."; the one-day steps are "Day 1: set up / Day 1: first load / Day 2: live"; the Arabic hero picture label reads "اليوم، قبل 7:00". The post URL `/blog/opera-to-morning-meeting/` keeps its slug so links don't break (title changed). FAQ answers changed in `faq_content.py` and, where the seeded text is unchanged, in the database (migration `web 0010`, list in `apps/web/faq_changes_2026_12_13.py`). **Humanizer pass** on the rest: "Not another BI tool to build" contrast replaced by "The commercial setup, already built."; About no longer says "we don't measure ourselves against other BI companies"; fragment rows rewritten (integrations, security); "Every property speaks the same language" is now "One set of codes for every property". Claim fix: the closing CTA and blog CTA said "See your own data" while the demo uses sample data; now "See how Zyenth works." and "See these reports on sample hotel data." Form labels, errors, thank-you and 404/500 messages were already direct and are unchanged. 35 Arabic strings (948, 0 missing). The two catalogue lines that said "morning" now differ from the portal's `report_catalog.py`. 65 tests. |
| 2026-12-13 | Spam check moved from Google reCAPTCHA v3 to **Cloudflare Turnstile** on the demo, contact and job application forms. New `apps/leads/turnstile.py` (replaces `recaptcha.py`; checks `success` and the form's action, fails open if Cloudflare can't be reached), settings `TURNSTILE_SITE_KEY` / `TURNSTILE_SECRET_KEY` (replace `RECAPTCHA_*`; `RECAPTCHA_MIN_SCORE` is gone, Turnstile has no score). Managed widget, shown only when Cloudflare needs a click, placed above the Send button (`partials/turnstile_box.html`), with a short note below (`partials/turnstile_note.html`). Privacy, cookie and accessibility pages now name Cloudflare; the `_GRECAPTCHA` cookie row is gone. 1 Arabic string (948, 0 missing). Checked end to end in headless Edge against Cloudflare with the test keys: the always-pass key got a token, the server verified it and the lead was saved; the forced-click key shows the box above the button in Arabic, no JS errors. Account guide: `marketing/accounts/cloudflare_turnstile.md`. 65 tests. |
| 2026-12-13 | Analytics and search-engine ids from `.env`, using the names in `marketing/.env`: `GA4_MEASUREMENT_ID`, `CLARITY_PROJECT_ID`, `SEARCH_CONSOLE_VERIFICATION`, `BING_VERIFICATION`, `PLAUSIBLE_DOMAIN` (the last three win over Site settings). GA4 and Clarity load from the new `static/js/analytics.js` only after the visitor presses Accept in a new cookie banner, which shows only when one of the two ids is set; Cookie settings in the footer opens it again, and rejecting after accepting deletes the analytics cookies. `/thanks/` sends a `generate_lead` event (demo or contact) through a consent-gated `zyTrack()` queue. Cookie policy (new analytics table, `analytics-consent` storage, "Your choice" replaces "Why there is no cookie banner") and privacy policy (consent basis, retention, Google and Microsoft as processors) updated. 7 Arabic strings (949, 0 missing). Checked in headless Edge: banner on first visit, no Google or Microsoft script before a choice, Accept loads both and sends the queued lead, Reject removes `_ga` and the scripts; EN and AR at 1366 and 390 px. 3 new tests, 64 in all. |
| 2026-12-09 | About FAQ "Are you a BI company?" reworded to match the About page ("We measure ourselves by your morning, not against other BI tools…"). Data migration `web 0009` updates the stored answer only where it still has the seeded text, so an answer edited in the admin is kept. 61 tests. |
| 2026-12-09 | Insights and alerts, and figures that add up. New platform page `/platform/insights/` ("Your data speaks before you ask"): alerts, recommendations and patterns from the portal's 13 daily rules, the 13 questions listed, and AI Insights shown as coming next (the portal marks it "Coming soon"). New home section after the AI forecast, new product picture `visuals/insights.html`, 3 FAQs in EN/AR, new post "When data speaks" in EN and AR (`content/blog/*/data-that-speaks.md`). About now says seven tools. Product pictures: the dashboard is derived from occupancy and ADR (RevPAR 167 = 81.4% × 205; room revenue USD 3.00M = RevPAR × 18,000 available room nights, so revenue and RevPAR show the same +4.8% / +1.5% / +9.9%); AED replaced by USD everywhere (dashboard, forecast chart in USD M, ADRs in the stay, mix and reservation pictures); the stay picture's "nights to watch" had the wrong weekdays (Thu 10 is a Saturday when the 1st is a Thursday) and its summary line is now computed (6,500 room nights, 83.9%, ADR 214, RevPAR 179). New tests check RevPAR = occupancy × ADR, no AED, and weekdays. 46 Arabic strings (0 missing). 61 tests. |
| 2026-12-09 | Company pages, careers, partners, reCAPTCHA, legal pages, French off. **About**: slogan kept as "Built for what's next"; new team, partners (Systems, Booking engines, Solutions, Hotels) and offices sections, each from the admin and hidden while empty (team cards: photo or initials, role, bio, LinkedIn, e-mail; a partner logo links only when it has a website). Offices also on /contact/. **Careers** (`apps/careers`): /careers/ (open roles or "No open positions right now" plus an open application), /careers/<slug>/ with `JobPosting` JSON-LD, application form with résumé upload (PDF/Word up to 5 MB, checked by first bytes), stored in `PRIVATE_MEDIA_ROOT` and downloadable by staff only from the admin; notice e-mail to the new `careers_email` setting without the file. In the menu, footer, sitemap; 3 careers FAQs in EN/AR. **reCAPTCHA v3** on demo, contact and application forms (`apps/leads/recaptcha.py`): Google's script loads on first touch of a form; score below `RECAPTCHA_MIN_SCORE` (0.5) or a wrong action shows a message; if Google can't be reached the form is accepted (other spam checks still apply); off while the keys are empty. **Legal**: privacy policy rewritten (UAE PDPL as the main law, GDPR/UK GDPR, legal-basis table, retention incl. applications 12 months, transfers, rights, authorities), cookie policy (adds `_GRECAPTCHA`, `sessionid`, local and session storage), terms (UAE law, Dubai courts, partner links, applications), new modern slavery and human trafficking statement, accessibility statement and company information page; company details come from Site settings via `[[tokens]]`. **French switched off**: `LANGUAGES` is EN/AR, `/fr/` redirects 301, French posts and pages are skipped on import and left out of the sitemap, French admin fields hidden (values kept); migrations `blog 0004`, `leads 0004`, `web 0005`–`0007`, `careers 0001`. 61 new Arabic strings (0 missing). Checked in headless Edge (About and careers EN 1440 px, job page AR 520 px, /fr/pricing/ → 301 /pricing/). 57 tests. |
| 2026-12-09 | SEO audit with the claude-seo skills (crawl of 500 pages, all 200, no broken links, redirect chains or missing alt text; then every sitemap page in EN/AR/FR, 602 pages, through the test client). Fixed: (1) AR/FR report guides pointed their canonical at English but listed `ar`/`fr` hreflang, and AR/FR legal pages served the English text under a self canonical (3 copies of each); both now canonical to English with `en` + `x-default` only. (2) Titles over 60 characters: 174 → 1 (the brand suffix is dropped past 51 characters, shorter guide wording, `seo_title` for 7 posts, 4 French titles rewritten). (3) Descriptions over 160: 40 → 3 (7 post descriptions, 21 French and 3 Arabic translations, 3 English strings; the remaining 3 are one catalogue text shared with the portal). Terms description was 43 characters. (4) Blog category pages had one-word titles ("PMS · Zyenth", the same in EN and FR) and the blog's description; empty "Product news" was indexable and in the sitemap. (5) Blog page 2+ pointed its canonical at page 1. (6) JSON-LD: empty `sameAs`, "Zyenth team" typed as a Person (now the Organization; Person only with a profile link), `articleSection: null`. (7) HTML was sent uncompressed. New field `Post.seo_title` (migration `blog.0003`). 6 new strings, AR and FR filled (843, 0 missing). 44 tests. |
| 2026-12-09 | About page rewritten around the slogan "We build what's next" (humanizer pass). New sections: the problem we solve, mission and vision cards, who builds it (a team from revenue management, commercial, sales and marketing, with a data science background, writing reports for each stakeholder's question), the six platform tools linking to their pages (`copy.FEATURES`), and what's next (AI forecast today, more data sources, reports built on request). The page says plainly that we don't measure ourselves against other BI companies. Third promise card renamed "We build what's next"; page description updated. 27 strings, AR and FR filled. Checked in headless Edge (EN 1440 px, AR 520 px, FR). The about FAQ ("Are you a BI company?") is unchanged because it is seeded in the database. 37 tests. |
| 2026-12-09 | Each blog post without a picture now gets its own drawn cover. `apps/blog/covers.py` picks one of eight chart shapes (bars with a trend line, area, code mapping flow, heat grid, donut with bars, sparklines, ranking bars, scatter) from the slug and seeds its numbers from it, so a post keeps the same cover in every language and two posts with the same shape still look different. Rendered by the `post_cover` tag in `site_tags`. Covers keep the category's blue and now use fixed hex blues (`#01579B`, `#0277BD`, `#023460`, `#06131E`): `bg-brand-700` turned light blue in dark mode and washed out the charts. Of today's 9 posts no two in the same category share a shape. 37 tests (new: cover stable per slug, different between posts, no gold or teal). |
| 2026-12-09 | SEO and message pass (claude-seo, UI/UX Pro Max and taste skills, read by hand). Page titles now carry search words and stay under about 60 characters in EN/AR/FR: e.g. "Hospitality BI and revenue intelligence on any PMS" (home), "143 hotel reports: revenue, pace, forecast and more", "<report> report for hotels: how to read it" (guides), "Pricing: plans for hotels, groups and owners", "Hotel revenue management blog"; About no longer reads "About Zyenth · Zyenth". Descriptions rewritten for home (was 170 chars), about, blog, demo and area pages (area pages add the report count). JSON-LD: pricing lists each plan with a set price as an `Offer` (none yet: Starter and Essentials have no price in the admin); guide pages add a `TechArticle`. Home "Why Zyenth" block: "Not another BI tool to build. Your commercial setup, ready." with the blank-canvas line, same positioning, said as a strength. 22 strings, AR and FR filled (819, 0 missing). New test: unique titles of 21 to 66 characters on 12 pages in 3 languages, plus offer and article markup. 36 tests. |
| 2026-12-09 | Whole-site design pass, one hue: everything outside the product pictures is now blue and its gradients. Dark-mode headline gradient and the `em` gradient on dark bands went from gold to sky (`#CBE8FB → #81D4FA → #4FB3EE`). Report-area tones (`catalog.py` `TONES`) were purple/brown/teal/blue, now four blue depths (`#01579B`, `#0277BD`, `#023460`, `#1A72B8`, each over 4:1 on its tile). Amber is gone from "Coming soon" tags, extra-feed source chips (now a dashed blue outline), the last timeline dot (home, integrations), demo step 3 and the blog preview banner. Blog covers: teal and gold accents now blue/white. Chart series in the product pictures (last year, target, forecast) use light/dark blue; up/down and status colours stay. Section eyebrows are now a plain label with a short rule; the pill look (`.eyebrow-pill`) is kept for page heroes only. Section padding on phones 80 → 64 px. 500 page uses the site's paper colour and sans heading. Accessibility: smallest UI text raised from 10.2–11.5 px to 12 px; footer, area-card, RSS and table-of-contents links are now at least 24 px tall; blog category chips mark the current one (`aria-current`) and the list has an h2 (headings jumped h1→h3). Arabic: letter spacing reset (`:lang(ar)`), which split joined letters in eyebrows and labels, and the blog cover label no longer uses the monospace font. Audit in headless Edge (20 pages, EN and AR, 1440/390, light/dark): no overflow, no contrast failures, no JS errors; remaining small target is the consent checkbox (its label is clickable). 36 tests. |
| 2026-12-09 | Wording pass over all site text (page copy, FAQs, catalogue, 143 report guides, glossary, blog, legal) to remove AI-sounding patterns. Removed verbless closers ("Effort, measured.", "Reputation, benchmarked.", "No surprises at month-end.") from about 40 report descriptions and the matching guide leads; dropped "really"/"actually" used for emphasis; rewrote sales openers in 9 area descriptions. Fixed two claims that contradicted "no guest PII" ("loyal guests by name", "people worth knowing personally") and two unconfirmed ones ("smarter insights", emissions "falling"). 21 translated strings changed, AR and FR filled (813 strings, 0 missing). 8 English posts edited (re-imported by `import_content`). The portal's `report_catalog.py` got the same edits (django/bi `cc01c48`). FAQs unchanged. Privacy policy now lists every demo-form field (rooms and PMS were missing) and the referring site. 35 tests. |
| 2026-12-09 | UI review of pricing and report pages. Small text: `--color-ink-3` darkened to `#5B6E80` (light, was 3.1:1, now 4.9:1 on paper) and `#7F96A8` (dark, 5:1 on cards). Article prose (FAQs on every page, blog, about, legal) had lost its colours: `.prose` from the typography plugin sits in the utilities layer and beat the layered `.prose-site`, so answers were grey-700 on the dark theme (about 2:1); the colour variables are now unlayered (width unchanged). `/reports/` no longer scrolls sideways on phones (the "Up close" grids sized to the product picture; now `grid-cols-1` + `min-w-0`). Pricing FAQ "How is the price worked out?" added in Arabic and French (`faq_content.py`; migration `web.0004` adds it where the pricing FAQs are already seeded). Checked in headless Edge at 1440 and 390 px, EN and AR, light and dark. 35 tests. |
| 2026-12-09 | Animated report previews: every report has a looping picture (12 chart kinds: trend, bars, pickup, heatmap, ranking, movers, mix, calendar, table, funnel, gauge, timeline) drawn in HTML/SVG with fictional numbers seeded by the report slug (`apps/web/guides/preview.py`, `templates/visuals/report_preview.html`). Large on each guide page, compact on area-page cards; still for visitors who turn motion off. 35 tests. |
| 2026-12-09 | Report guides: one page per report at `/reports/<area>/<report>/` (143), with a shared glossary of 100 measures (`apps/web/guides/`). Linked from area pages, the catalogue and carousel cards; English-only sitemap section; listed in `llms.txt`. `guides.problems()` (tested) keeps guides in step with the catalogue. 34 tests. |
| 2026-12-09 | Plans: pricing type `fixed` or `quote`, optional "Starting at", price validated (no price on a quote plan). Only Enterprise shows "Talk to us"; Starter and Essentials show no price until one is set (migration `web.0003` moved existing plans). Price rows reserve the same height so buttons line up. 29 tests. |
| 2026-12-09 | Demo form: optional "Total number of rooms" (`Lead.room_count`, 1 to 1,000,000; in the admin list, CSV export and notification e-mail; AR/FR). Development static URLs carry `?v=<modified time>` (`apps/web/storage.py`) so a rebuilt CSS shows on a normal refresh. 28 tests. |
| 2026-12-09 | Blog category "Opera PMS" renamed to "PMS" (slug `opera` → `pms`, URL `/blog/category/pms/`); migration `blog.0002` moves existing posts. |
| 2026-12-09 | Section labels are now soft chips with a glowing dot instead of a leading dash (light, dark, blue bands, RTL), including blog categories, the featured post, solution cards and report highlights (`.eyebrow`, small `.eyebrow-sm`). |
| 2026-12-09 | Dark theme in the portal's glass style, gradient headlines, softer motion. Separate pages for each feature, solution and report area, plus integrations, pricing (plans from the admin), data we collect and about. FAQs on every page (92 seeded). No "Power BI" wording; any PMS, not only OPERA. Footer with company and social links. Six new posts. 600 new strings in AR and FR. 27 tests. |
| 2026-12-09 | Plus Jakarta Sans headlines; report catalogue (143 reports, carousel, search, area pages); lead field `uses_opera` renamed to `pms`. |
| 2026-12-09 | First version: replaces `zyenos_build` (accounts, API, payments and contracting removed). Pages, blog, leads, SEO/AI files, EN/AR/FR, 20 tests. |
