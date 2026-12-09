"""Report guides: one page per report at /reports/<area>/<report>/, written in English.

Each guide (in part1..part4) is a dict:
    lead      a paragraph: what the report is for
    ask       questions the report answers
    shows     (title, text) pairs: what is on the report
    measures  keys of glossary.GLOSSARY used by the report (may be empty)
    read      how to read it
    act       what to do with it
    who       roles that use it
    watch     optional note (data needed, a rule worth knowing)
    related   slugs of other reports

Write what the report is for and how to use it, from its catalogue description and standard hotel practice. Don't
describe screens, buttons or numbers the portal doesn't have. `problems()` lists gaps; a test keeps it empty.
"""
from .. import catalog
from .glossary import GLOSSARY
from .part1 import GUIDES as _P1
from .part2 import GUIDES as _P2
from .part3 import GUIDES as _P3
from .part4 import GUIDES as _P4
from .preview import SPEC, build as build_preview

GUIDES = {**_P1, **_P2, **_P3, **_P4}
REQUIRED = ('lead', 'ask', 'shows', 'measures', 'read', 'act', 'who', 'related')


def _index():
    """report slug -> (group, report tuple) for every report in the catalogue."""
    return {r[0]: (g, r) for g in catalog.GROUPS for r in g['reports']}


def problems():
    """Every way the guides are out of step with the catalogue or the glossary. Empty when all is well."""
    index, out = _index(), []
    for slug in index:
        if slug not in GUIDES:
            out.append(f'no guide for {slug}')
    for slug, g in GUIDES.items():
        if slug not in index:
            out.append(f'guide {slug} is not in the catalogue')
        out += [f'{slug}: missing {k}' for k in REQUIRED if k not in g]
        out += [f'{slug}: unknown measure {m}' for m in g.get('measures', []) if m not in GLOSSARY]
        out += [f'{slug}: unknown related {r}' for r in g.get('related', []) if r not in index or r == slug]
    out += [f'no preview spec for {slug}' for slug in index if slug not in SPEC]
    return out


def find(area_slug, report_slug):
    """The guide page's data, or None when the area/report pair doesn't exist."""
    index = _index()
    if report_slug not in index or report_slug not in GUIDES:
        return None
    group, _r = index[report_slug]
    if group['slug'] != area_slug:
        return None
    area = next(a for a in catalog.areas() if a['slug'] == area_slug)
    report = next(r for r in area['reports'] if r['slug'] == report_slug)
    english = next(r[2] for r in group['reports'] if r[0] == report_slug)
    g = GUIDES[report_slug]
    related = []
    for slug in g['related']:
        rg, rr = index[slug]
        related.append({'slug': slug, 'name': rr[1], 'area_slug': rg['slug'], 'area_name': rg['name'],
                        'description': rr[2]})
    siblings = [r for r in area['reports'] if r['slug'] != report_slug]
    return {
        'area': area, 'report': report, 'summary': english, 'guide': g,
        'measures': [GLOSSARY[m] for m in g['measures']], 'related': related, 'siblings': siblings,
        'pv': build_preview(report_slug, report['name'], area['name'], g['measures']),
    }


def previews(area):
    """Compact previews for an area page's report cards: {report slug: preview}."""
    return {r['slug']: build_preview(r['slug'], r['name'], area['name'], GUIDES.get(r['slug'], {}).get('measures', ()))
            for r in area['reports']}


def all_pages():
    """(area slug, report slug) for every guide, in catalogue order (sitemap, llms.txt)."""
    return [(g['slug'], r[0]) for g in catalog.GROUPS for r in g['reports'] if r[0] in GUIDES]
