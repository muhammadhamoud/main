# CLAUDE.md

Marketing site for roinsight.com. [README.md](README.md) is the full reference (commands, content workflow, deployment). This file covers the rules that are easy to break.

## Layout

| Path | What it is |
|---|---|
| `config/` | Settings (`base`, `dev`, `prod`), URLs (machine files outside `i18n_patterns`, pages inside) |
| `apps/web/` | Pages, nav (`nav.py`), page copy (`copy.py`), SEO files, sitemap, JSON-LD (`templatetags/site_tags.py`), fictional demo data |
| `apps/blog/` | Posts, categories, Markdown import (`content.py`) |
| `apps/leads/` | Demo/contact forms, anti-spam, notifications |
| `templates/visuals/` | Product pictures drawn in HTML/SVG |
| `assets/site.css` | Tailwind source. Output `static/css/site.css` is committed |
| `content/` | Markdown posts and legal pages per language |
| `locale/` | `.po`/`.mo`, managed with `scripts/i18n.py` |

## Rules

- **Collect leads only.** No accounts, API, payments or login on this site. Sign-in links go to `APP_SIGNIN_URL`.
- **No real hotel data.** Pictures use `demo_data.py` only. Don't screenshot the portal's real data into the site.
- **Claims must match what the portal does.** Don't add numbers, customer names, certifications or promises that aren't confirmed.
- **Every visible string is translated.** Use `{% translate "..." %}` (not `blocktranslate`, which `scripts/i18n.py` doesn't parse) or `_()` in Python; then `extract`, fill AR and FR, `compile`. Commit the `.mo` files.
- **RTL:** use logical utilities (`ms-`, `me-`, `ps-`, `start-`, `end-`), not `ml-`/`left-`. Product pictures keep `dir="ltr" lang="en"`.
- **CSS:** after template changes that add classes, run `npm run build:css` and commit `static/css/site.css`. Tailwind v4 can't `@apply` custom classes.
- **Keep it light:** no JS libraries, lazy-load tour panels (`<template data-lazy>`) and images.
- **Wording:** say "business intelligence reporting", never "Power BI"; say "any PMS", not only OPERA (a test checks for "Power BI").
- **Dark mode:** colours come from the `--color-*` variables in `assets/site.css` (`:root` and `.dark`). Don't hard-code light colours; product pictures (`.frame`) stay light.
- **Report guides** (`apps/web/guides/`): when a report is added to `catalog.py`, add its guide and a chart kind in `guides/preview.py` `SPEC` too (`guides.problems()`, tested, fails otherwise). Preview numbers are fictional and seeded by slug. Describe what the report is for, not screens the portal doesn't have.
- **New page:** add the view, URL, nav entry (`nav.py`), sitemap item, a `Faq.PAGES` key with FAQs in `faq_content.py`, and a test.
- **No browser dialogs** (`confirm()`/`alert()`).
- Never print or commit `.env`.

## Verify a change

```powershell
.venv\Scripts\python manage.py test
.venv\Scripts\python manage.py check
```

For visual changes, check desktop and mobile in EN and AR (RTL) with headless Edge. Update the README roadmap and changelog in the same task.
