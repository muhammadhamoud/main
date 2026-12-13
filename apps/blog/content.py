"""Import Markdown files into posts and pages (used by `manage.py import_content` and the admin's upload).

A file starts with front matter:

    ---
    title: Like for like: comparing hotels fairly
    seo_title: Like-for-like hotel comparison   # optional, shorter title for search results
    slug: like-for-like
    description: One or two sentences for search results and cards.
    language: en              # or from the folder: content/blog/<lang>/
    category: revenue-management
    author: roinsight-team
    tags: KPIs, portfolio
    date: 2026-12-01
    status: published         # or draft
    featured: false
    translation_key: like-for-like
    cover_alt: ...
    ---
    Body in Markdown.

A file that has not changed since its last import is skipped (hash), so the command can run on every deploy.
Editing an imported post in the admin and then changing its file again: the file wins."""
from datetime import datetime

from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify

from apps.web.markdown import content_hash, parse_front_matter
from apps.web.models import Page

from .models import Author, Category, Post

LANGS = {code for code, _ in settings.LANGUAGES}


def _bool(value):
    return str(value).strip().lower() in ('1', 'true', 'yes', 'on')


def _date(value):
    if not value:
        return timezone.now()
    for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try:
            return timezone.make_aware(datetime.strptime(value.strip(), fmt))
        except ValueError:
            continue
    raise ValueError(f'date "{value}" is not YYYY-MM-DD')


def import_post(raw, *, language=None, source_path='', force=False):
    """Create or update one post from a Markdown file's text. Returns (post, 'created' | 'updated' | 'unchanged')."""
    meta, body = parse_front_matter(raw)
    lang = (meta.get('language') or language or 'en').lower()
    if lang not in LANGS:
        raise ValueError(f'language "{lang}" is not one of {sorted(LANGS)}')
    title = meta.get('title') or ''
    if not title:
        raise ValueError('front matter has no title')
    slug = meta.get('slug') or slugify(title, allow_unicode=True)
    digest = content_hash(raw)
    post = Post.objects.filter(language=lang, slug=slug).first()
    if post and post.source_hash == digest and not force:
        return post, 'unchanged'
    created = post is None
    post = post or Post(language=lang, slug=slug)
    post.title = title
    post.seo_title = meta.get('seo_title', '')[:70]
    post.description = meta.get('description', '')[:220]
    post.body = body
    post.tags = meta.get('tags', '')
    post.translation_key = meta.get('translation_key', '') or post.translation_key or slug
    post.status = Post.PUBLISHED if meta.get('status', 'draft').lower() == 'published' else Post.DRAFT
    post.published_at = _date(meta.get('date'))
    post.featured = _bool(meta.get('featured', 'false'))
    post.noindex = _bool(meta.get('noindex', 'false'))
    post.cover_alt = meta.get('cover_alt', '')
    if meta.get('category'):
        cat_slug = slugify(meta['category'])
        post.category, _ = Category.objects.get_or_create(slug=cat_slug, defaults={'name': meta['category'].replace('-', ' ').capitalize()})
    if meta.get('author'):
        a_slug = slugify(meta['author'])
        post.author, _ = Author.objects.get_or_create(slug=a_slug, defaults={'name': meta['author'].replace('-', ' ').title()})
    post.source_path = source_path[:240]
    post.source_hash = digest
    post.save()
    return post, 'created' if created else 'updated'


def import_page(raw, *, language=None, source_path='', force=False):
    meta, body = parse_front_matter(raw)
    lang = (meta.get('language') or language or 'en').lower()
    slug = meta.get('slug') or slugify(meta.get('title', ''))
    if not slug or lang not in LANGS:
        raise ValueError('page needs a title or slug and a known language')
    digest = content_hash(raw)
    page = Page.objects.filter(language=lang, slug=slug).first()
    if page and page.source_hash == digest and not force:
        return page, 'unchanged'
    created = page is None
    page = page or Page(language=lang, slug=slug)
    page.title = meta.get('title', slug.title())
    page.description = meta.get('description', '')[:200]
    page.body = body
    page.footer_order = int(meta.get('order', page.footer_order or 10))
    page.show_in_footer = _bool(meta.get('footer', 'true'))
    page.source_hash = digest
    page.save()
    return page, 'created' if created else 'updated'


def import_tree(root=None, force=False):
    """Every .md under content/blog/<lang>/ and content/pages/<lang>/. Returns a list of (path, result or error)."""
    root = root or settings.CONTENT_DIR
    results = []
    for kind, fn in (('blog', import_post), ('pages', import_page)):
        base = root / kind
        if not base.exists():
            continue
        for path in sorted(base.rglob('*.md')):
            rel = path.relative_to(root).as_posix()
            folder_lang = path.parent.name if path.parent.name in LANGS else None
            if folder_lang is None and path.parent.name in settings.LANGUAGE_NATIVE:
                results.append((rel, 'skipped: language switched off'))
                continue
            try:
                obj, result = fn(path.read_text(encoding='utf-8'), language=folder_lang, source_path=rel, force=force)
                results.append((rel, result))
            except ValueError as exc:
                results.append((rel, f'error: {exc}'))
    return results
