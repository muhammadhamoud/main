# Zyenth marketing site

The public website at **zyenth.com**. It presents the product, shows the reports and collects leads (demo requests and contact messages). The product itself is the portal at **app.zyenth.com** (`dajngo/bi`). This site has no accounts, API or payments.

Django 5.2, server-rendered, Tailwind v4. English at `/`, Arabic (RTL) at `/ar/`, French at `/fr/`. The only JavaScript is `static/js/site.js` (no libraries).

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
| `python manage.py seed_site` | Creates blog categories (EN/AR/FR names), the `zyenth-team` author, the pricing plans (Starter, Essentials, Enterprise) and the FAQs from `apps/web/faq_content.py`, then runs `import_content`. Safe to re-run: existing plans and FAQs are left alone. |
| `python manage.py seed_site --refresh-faqs` | Deletes and recreates the FAQs from `faq_content.py`. Overwrites FAQ edits made in the admin. |
| `python manage.py import_content` | Imports `content/blog/<lang>/*.md` and `content/pages/<lang>/*.md`. Idempotent: a file is only re-imported when its hash changes. |
| `python manage.py test` | 35 tests (every report has a complete guide and an animated preview, and every guide page renders): every page in every language (including each feature, solution and report-area page), unknown slugs 404, pricing plans, FAQ language rules, sitemap, no "Power BI" wording, SEO files, blog rules, lead form and anti-spam. |
| `npm install` then `npm run build:css` | Rebuilds `static/css/site.css` from `assets/site.css`. `npm run dev:css` watches. |
| `python scripts/i18n.py extract` | Collects strings from templates (`{% translate %}`) and Python `_()` into `locale/<lang>/LC_MESSAGES/django.po`. |
| `python scripts/i18n.py missing` / `fill <lang> <file.json>` / `compile` | Lists untranslated strings, fills them from a JSON map, writes the `.mo` files. No gettext install needed. |

## 3. Pages and URLs

| URL | Page |
|---|---|
| `/` | Home: hero, "works with" strip, positioning band, product tour (lazy-loaded tabs), report carousel, AI forecast, connected in one day, pricing teaser, blog, FAQ |
| `/platform/` and `/platform/<slug>/` | Platform overview and one page per feature: `dashboard`, `bi-reporting`, `ai-forecasting`, `code-mappings`, `data-health`, `users-access` (copy in `apps/web/copy.py`) |
| `/reports/` and `/reports/<slug>/` | Full catalogue (143 reports in 27 areas, search and team filter) and one page per report area, with generated FAQs (`apps/web/catalog.py`) |
| `/reports/<area>/<report>/` | A guide for every report (143), with an animated preview (`guides/preview.py`: chart kind per report in `SPEC`): overview, questions it answers, what is on it, measures explained, how to read it, what to do next, who uses it, data needed, related reports, FAQ. Content in `apps/web/guides/` (English; AR/FR pages show it in English with the canonical on the English URL) |
| `/solutions/` and `/solutions/<slug>/` | `hotels`, `hotel-groups`, `owners`, `restaurants` |
| `/integrations/`, `/pricing/`, `/data-we-collect/`, `/about/`, `/security/` | Other product pages. Every page has its own FAQ set |
| `/demo/`, `/contact/`, `/thanks/` | Lead forms |
| `/blog/`, `/blog/category/<slug>/`, `/blog/<slug>/`, `/blog/<slug>.md`, `/blog/feed/` | Blog, raw Markdown, RSS |
| `/legal/<slug>/` | Markdown pages (privacy, terms, cookies) |
| `/sitemap.xml`, `/robots.txt`, `/llms.txt`, `/llms-full.txt`, `/.well-known/security.txt`, `/site.webmanifest`, `/healthz` | Machine files (not language-prefixed) |
| `/manage/` | Admin (`ADMIN_PATH`) |

Light and dark themes: the toggle in the header stores the choice in `localStorage`; without a choice the site follows the system setting. Product pictures (`.frame`) always stay light.

Product pictures are HTML/SVG drawn in the portal's style with **fictional data** (`apps/web/demo_data.py`, `templates/visuals/`). No real hotel data is shown anywhere on the site.

## 4. Managing content

Everything is managed in the admin at `/manage/`:

| Admin section | Use |
|---|---|
| Site settings | Company details (address, registration) and social links shown in the footer, announcement bar (per language), default OG image, search-console verification codes, Plausible domain |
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
slug: like-for-like
description: One sentence for search results and cards.
category: revenue
tags: pace, forecasting
author: zyenth-team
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
- JSON-LD graph: Organization, WebSite, WebPage, SoftwareApplication (home), an ItemList of SiteNavigationElement (home, a hint for Google sitelinks, which can't be forced), BreadcrumbList, FAQPage, BlogPosting.
- Sitemap with language alternates, always on `SITE_URL` whatever host served the request.
- `robots.txt` explicitly allows AI crawlers (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot and others) and hides the admin.
- `llms.txt` (summary and links) and `llms-full.txt` (full text of pages and posts) for AI assistants; every post is also served as raw Markdown.

## 6. Leads

The forms save a `Lead` first, then e-mail `LEADS_NOTIFY`. A mail failure never loses the lead. Spam protection: hidden honeypot field, a signed timestamp (submissions faster than 3 s or older than 24 h are dropped), and a per-IP limit (`LEADS_RATE_LIMIT` per hour). UTM parameters and the page language are recorded.

## 7. Deployment

The server has no npm and no gettext, so **commit the built `static/css/site.css` and the `.mo` files**.

1. `.env` from `.env.example` with a real `SECRET_KEY`, SMTP settings and `LEADS_NOTIFY`.
2. `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py collectstatic --noinput`, `python manage.py seed_site` (first time).
3. Run it:
   - **cPanel:** Python app pointing at `passenger_wsgi.py`; set `SERVE_MEDIA=True` if the web server doesn't serve `media/`.
   - **IIS / Windows:** `python serve.py` (waitress, `PORT` default 8010) behind an IIS reverse proxy.
4. `python manage.py check --deploy` should only warn about HSTS subdomains/preload (left off on purpose, because `app.zyenth.com` is a separate site).

Verified on 2026-12-09 with prod settings: `collectstatic` copied 145 files (405 post-processed, hashed `site.<hash>.css`), `/`, `/ar/`, `/blog/`, `/demo/` return 200 and an unknown page 404.

## 8. Roadmap

| Item | Status |
|---|---|
| EN/AR/FR site, blog, leads, SEO/AI files, admin | Done |
| Real customer logos and testimonials | Waiting for approval from customers |
| Legal pages reviewed by a lawyer | To do before launch |
| AI drafting in the admin (generate a post draft from a brief, saved as draft for review) | Not built |
| Separate SEO pages, pricing plans, dark theme, report catalogue, 7 blog posts | Done |
| Report guides for all 143 reports | Done (English) |
| Arabic and French report guides | To do |
| Starter and Essentials prices, company details and social links | Fill in the admin |
| Arabic and French versions of all posts, legal pages and report descriptions | Partly done (one post; report descriptions are English only) |
| Arabic and French FAQs for feature, solution and report-area pages | To do (EN only today) |
| Confirm claims: one-day connection, 30-day money back, ML forecast, POS and finance feeds | To do before launch |
| Analytics (Plausible) | Setting exists; add the domain when the account is ready |
| Case studies section | Later, once customers agree |

## 9. Changelog

| Date | Change |
|---|---|
| 2026-12-09 | Wording pass over all site text (page copy, FAQs, catalogue, 143 report guides, glossary, blog, legal) to remove AI-sounding patterns. Removed verbless closers ("Effort, measured.", "Reputation, benchmarked.", "No surprises at month-end.") from about 40 report descriptions and the matching guide leads; dropped "really"/"actually" used for emphasis; rewrote sales openers in 9 area descriptions. Fixed two claims that contradicted "no guest PII" ("loyal guests by name", "people worth knowing personally") and two unconfirmed ones ("smarter insights", emissions "falling"). 21 translated strings changed, AR and FR filled (813 strings, 0 missing). 8 English posts edited (re-imported by `import_content`). The portal's `report_catalog.py` got the same edits (dajngo/bi `cc01c48`). FAQs unchanged. Privacy policy now lists every demo-form field (rooms and PMS were missing) and the referring site. 35 tests. |
| 2026-12-09 | Animated report previews: every report has a looping picture (12 chart kinds: trend, bars, pickup, heatmap, ranking, movers, mix, calendar, table, funnel, gauge, timeline) drawn in HTML/SVG with fictional numbers seeded by the report slug (`apps/web/guides/preview.py`, `templates/visuals/report_preview.html`). Large on each guide page, compact on area-page cards; still for visitors who turn motion off. 35 tests. |
| 2026-12-09 | Report guides: one page per report at `/reports/<area>/<report>/` (143), with a shared glossary of 100 measures (`apps/web/guides/`). Linked from area pages, the catalogue and carousel cards; English-only sitemap section; listed in `llms.txt`. `guides.problems()` (tested) keeps guides in step with the catalogue. 34 tests. |
| 2026-12-09 | Plans: pricing type `fixed` or `quote`, optional "Starting at", price validated (no price on a quote plan). Only Enterprise shows "Talk to us"; Starter and Essentials show no price until one is set (migration `web.0003` moved existing plans). Price rows reserve the same height so buttons line up. 29 tests. |
| 2026-12-09 | Demo form: optional "Total number of rooms" (`Lead.room_count`, 1 to 1,000,000; in the admin list, CSV export and notification e-mail; AR/FR). Development static URLs carry `?v=<modified time>` (`apps/web/storage.py`) so a rebuilt CSS shows on a normal refresh. 28 tests. |
| 2026-12-09 | Blog category "Opera PMS" renamed to "PMS" (slug `opera` → `pms`, URL `/blog/category/pms/`); migration `blog.0002` moves existing posts. |
| 2026-12-09 | Section labels are now soft chips with a glowing dot instead of a leading dash (light, dark, blue bands, RTL), including blog categories, the featured post, solution cards and report highlights (`.eyebrow`, small `.eyebrow-sm`). |
| 2026-12-09 | Dark theme in the portal's glass style, gradient headlines, softer motion. Separate pages for each feature, solution and report area, plus integrations, pricing (plans from the admin), data we collect and about. FAQs on every page (92 seeded). No "Power BI" wording; any PMS, not only OPERA. Footer with company and social links. Six new posts. 600 new strings in AR and FR. 27 tests. |
| 2026-12-09 | Plus Jakarta Sans headlines; report catalogue (143 reports, carousel, search, area pages); lead field `uses_opera` renamed to `pms`. |
| 2026-12-09 | First version: replaces `zyenos_build` (accounts, API, payments and contracting removed). Pages, blog, leads, SEO/AI files, EN/AR/FR, 20 tests. |
