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
| `python manage.py seed_site` | Creates blog categories (EN/AR/FR names), the `zyenth-team` author and the FAQs in three languages, then runs `import_content`. Safe to re-run. |
| `python manage.py import_content` | Imports `content/blog/<lang>/*.md` and `content/pages/<lang>/*.md`. Idempotent: a file is only re-imported when its hash changes. |
| `python manage.py test` | 20 tests: every page in every language, SEO files, blog rules, lead form and anti-spam. |
| `npm install` then `npm run build:css` | Rebuilds `static/css/site.css` from `assets/site.css`. `npm run dev:css` watches. |
| `python scripts/i18n.py extract` | Collects strings from templates (`{% translate %}`) and Python `_()` into `locale/<lang>/LC_MESSAGES/django.po`. |
| `python scripts/i18n.py missing` / `fill <lang> <file.json>` / `compile` | Lists untranslated strings, fills them from a JSON map, writes the `.mo` files. No gettext install needed. |

## 3. Pages and URLs

| URL | Page |
|---|---|
| `/` | Home: hero, product tour (lazy-loaded tabs), reports, FAQ |
| `/platform/`, `/reports/`, `/solutions/`, `/security/` | Product pages |
| `/demo/`, `/contact/`, `/thanks/` | Lead forms |
| `/blog/`, `/blog/category/<slug>/`, `/blog/<slug>/`, `/blog/<slug>.md`, `/blog/feed/` | Blog, raw Markdown, RSS |
| `/legal/<slug>/` | Markdown pages (privacy, terms, cookies) |
| `/sitemap.xml`, `/robots.txt`, `/llms.txt`, `/llms-full.txt`, `/.well-known/security.txt`, `/site.webmanifest`, `/healthz` | Machine files (not language-prefixed) |
| `/manage/` | Admin (`ADMIN_PATH`) |

Product pictures are HTML/SVG drawn in the portal's style with **fictional data** (`apps/web/demo_data.py`, `templates/visuals/`). No real hotel data is shown anywhere on the site.

## 4. Managing content

Everything is managed in the admin at `/manage/`:

| Admin section | Use |
|---|---|
| Site settings | Announcement bar (per language), default OG image, search-console verification codes, Plausible domain |
| Posts | Write or edit posts, publish/unpublish, schedule (`published_at` in the future), feature, noindex, preview drafts |
| Posts → Import Markdown | Upload one or more `.md` files (for example drafted with AI and reviewed) |
| Categories, Authors | Blog taxonomy |
| FAQs | Per page and language; English is the fallback |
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
- JSON-LD graph: Organization, WebSite, WebPage, SoftwareApplication (home), BreadcrumbList, FAQPage, BlogPosting.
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
| Arabic and French versions of all posts and legal pages | Partly done (one post) |
| Analytics (Plausible) | Setting exists; add the domain when the account is ready |
| Case studies section | Later, once customers agree |

## 9. Changelog

| Date | Change |
|---|---|
| 2026-12-09 | First version: replaces `zyenos_build` (accounts, API, payments and contracting removed). Pages, blog, leads, SEO/AI files, EN/AR/FR, 20 tests. |
