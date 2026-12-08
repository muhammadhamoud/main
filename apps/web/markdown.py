"""Markdown to HTML for blog posts, pages and FAQ answers, plus the front matter of content files.

Content is written by the site team (admin or files in content/), so raw HTML in Markdown is allowed."""
import hashlib
import math
import re
import unicodedata

import markdown as md


def _slugify(value, separator):
    # Keeps Arabic letters (the default toc slugify drops every non-ASCII character).
    value = unicodedata.normalize('NFKC', str(value)).strip().lower()
    value = re.sub(r'[^\w\s-]', '', value, flags=re.UNICODE)
    return re.sub(r'[\s_-]+', separator, value).strip(separator)


def render_markdown(text):
    html = md.markdown(
        text or '',
        extensions=['extra', 'sane_lists', 'toc'],
        extension_configs={'toc': {'slugify': _slugify, 'toc_depth': '2-3'}},
        output_format='html',
    )
    # Pictures load lazily; tables scroll on phones.
    html = re.sub(r'<img (?![^>]*\bloading=)', '<img loading="lazy" decoding="async" ', html)
    html = html.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    return html


def headings(text):
    """(id, title) of the level-2 headings: the table of contents of a post."""
    out = []
    for line in (text or '').splitlines():
        m = re.match(r'^##\s+(.+?)\s*#*\s*$', line)
        if m:
            title = re.sub(r'[*_`]', '', m.group(1))
            out.append((_slugify(title, '-'), title))
    return out


def reading_minutes(text):
    words = len(re.findall(r'\w+', text or ''))
    return max(1, math.ceil(words / 200))


def parse_front_matter(raw):
    """Split `---\\nkey: value\\n---\\nbody` into (dict, body). Values are plain strings; lists are comma separated."""
    raw = raw.lstrip('﻿')
    meta = {}
    if raw.startswith('---'):
        parts = raw.split('\n---', 1)
        if len(parts) == 2:
            for line in parts[0].splitlines()[1:]:
                if ':' in line and not line.lstrip().startswith('#'):
                    key, value = line.split(':', 1)
                    meta[key.strip().lower()] = value.strip().strip('"').strip("'")
            raw = parts[1].lstrip('-').lstrip('\n')
    return meta, raw.strip() + '\n'


def content_hash(raw):
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()
