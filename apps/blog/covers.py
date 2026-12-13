"""Drawn covers for posts without a picture: one of eight chart shapes, with numbers seeded by the slug.

The same slug always gives the same cover (translations of a post share it), and two posts that land on the same
shape still differ because their numbers come from their own seed. Blues and white only, like the rest of the site.
SVG in a 300x120 box, stretched to the card by the template.
"""
import random
import zlib

from django.utils.safestring import mark_safe

SKY, WHITE = '#81D4FA', '#FFFFFF'
MOTIFS = 8


def motif_of(slug):
    return zlib.crc32(slug.encode()) % MOTIFS


def _bars(r):
    hs = [r.randint(40, 70)]
    for _ in range(8):
        hs.append(max(20, min(108, hs[-1] + r.randint(-12, 18))))
    out = []
    for i, h in enumerate(hs):
        actual = i < 6
        out.append(f'<rect x="{i * 34}" y="{120 - h}" width="22" height="{h}" rx="2" fill="{SKY if actual else WHITE}" '
                   f'fill-opacity="{.85 if actual else .25}"/>')
    pts = ' '.join(f'{i * 34 + 11},{120 - h - r.randint(4, 14)}' for i, h in enumerate(hs))
    out.append(f'<polyline points="{pts}" stroke="{WHITE}" stroke-width="2" stroke-dasharray="4 3" fill="none"/>')
    return out


def _area(r):
    ys = [r.randint(60, 100)]
    for _ in range(10):
        ys.append(max(12, min(105, ys[-1] + r.randint(-22, 16))))
    pts = [(i * 30, y) for i, y in enumerate(ys)]
    line = ' '.join(f'{x},{y}' for x, y in pts)
    peak = min(pts, key=lambda p: p[1])
    return [f'<polygon points="0,120 {line} 300,120" fill="{SKY}" fill-opacity=".22"/>',
            f'<polyline points="{line}" stroke="{SKY}" stroke-width="2" fill="none" stroke-linejoin="round"/>',
            f'<circle cx="{peak[0]}" cy="{peak[1]}" r="4.5" fill="{WHITE}"/>',
            f'<path d="M0 119H300" stroke="{WHITE}" stroke-opacity=".2"/>']


def _flow(r):
    ins = [y + r.randint(-6, 6) for y in (16, 44, 76, 104)]
    outs = [r.randint(30, 48), r.randint(74, 92)]
    out = []
    for y in ins:
        t = outs[0] if y < 60 else outs[1]
        out.append(f'<path d="M20 {y}H110C160 {y} 160 {t} 210 {t}H280" stroke="{SKY}" stroke-width="1.5" stroke-opacity=".9" fill="none"/>')
        out.append(f'<circle cx="20" cy="{y}" r="4" fill="{SKY}"/>')
    out += [f'<circle cx="280" cy="{t}" r="5" fill="{WHITE}"/>' for t in outs]
    return out


def _heat(r):
    out = []
    for row in range(4):
        for col in range(10):
            a = round(r.choice([.15, .3, .5, .7, .95]), 2)
            out.append(f'<rect x="{col * 30 + 2}" y="{row * 30 + 2}" width="26" height="26" rx="3" '
                       f'fill="{WHITE if a > .9 else SKY}" fill-opacity="{a}"/>')
    return out


def _donut(r):
    share = r.uniform(.45, .8)
    c = 2 * 3.14159 * 40
    out = [f'<circle cx="60" cy="60" r="40" stroke="{WHITE}" stroke-opacity=".2" stroke-width="14" fill="none"/>',
           f'<circle cx="60" cy="60" r="40" stroke="{SKY}" stroke-width="14" fill="none" stroke-dasharray="{c * share:.1f} {c:.1f}" '
           f'transform="rotate(-90 60 60)"/>']
    for i in range(4):
        w = r.randint(60, 150)
        out.append(f'<rect x="135" y="{14 + i * 26}" width="{w}" height="12" rx="2" fill="{SKY if i == 0 else WHITE}" '
                   f'fill-opacity="{.9 if i == 0 else .3}"/>')
    return out


def _sparks(r):
    out = []
    for k, (base, col, op) in enumerate([(25, WHITE, .9), (62, SKY, .9), (98, SKY, .45)]):
        y, pts = base, []
        for i in range(13):
            y = max(base - 16, min(base + 16, y + r.randint(-9, 9)))
            pts.append(f'{i * 25},{y}')
        out.append(f'<polyline points="{" ".join(pts)}" stroke="{col}" stroke-opacity="{op}" stroke-width="2" fill="none" stroke-linejoin="round"/>')
    return out


def _ranking(r):
    ws = sorted((r.randint(80, 290) for _ in range(5)), reverse=True)
    return [f'<rect x="0" y="{4 + i * 24}" width="{w}" height="14" rx="2" fill="{SKY if i < 2 else WHITE}" '
            f'fill-opacity="{.9 if i < 2 else .3}"/>' for i, w in enumerate(ws)]


def _scatter(r):
    out = [f'<path d="M0 {r.randint(50, 70)}H300" stroke="{WHITE}" stroke-opacity=".35" stroke-dasharray="5 4"/>']
    for _ in range(22):
        x, y = r.randint(6, 294), r.randint(8, 112)
        out.append(f'<circle cx="{x}" cy="{y}" r="{r.choice([3, 4, 5])}" fill="{SKY}" fill-opacity="{r.choice([.4, .7, .95])}"/>')
    out.append(f'<circle cx="{r.randint(180, 280)}" cy="{r.randint(15, 40)}" r="6" fill="{WHITE}"/>')
    return out


DRAW = [_bars, _area, _flow, _heat, _donut, _sparks, _ranking, _scatter]


def cover_svg(slug):
    """The cover's SVG for this slug."""
    slug = slug or 'roinsight'
    shapes = DRAW[motif_of(slug)](random.Random(zlib.crc32(slug.encode())))
    return mark_safe('<svg class="absolute inset-x-6 bottom-6 h-[55%] w-[calc(100%-3rem)]" viewBox="0 0 300 120" '
                     'preserveAspectRatio="none" fill="none">' + ''.join(shapes) + '</svg>')
