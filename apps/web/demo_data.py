"""Fictional figures for the product pictures (templates/visuals/). Never real client data.

Each function returns plain numbers and ready SVG paths, so the templates only lay them out."""
import math


def _path(values, width, height, lo=None, hi=None, pad=4):
    lo = min(values) if lo is None else lo
    hi = max(values) if hi is None else hi
    span = (hi - lo) or 1
    step = width / (len(values) - 1)
    pts = [(round(i * step, 1), round(height - pad - (v - lo) / span * (height - 2 * pad), 1)) for i, v in enumerate(values)]
    line = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
    area = line + f' L{width},{height} L0,{height} Z'
    return line, area


def dashboard():
    # 30 days of room revenue (thousands) this year and last year, with weekends higher.
    this_year = [round(118 + 34 * math.sin(i / 2.1) + (26 if i % 7 in (4, 5) else 0) + i * 1.2) for i in range(30)]
    last_year = [round(v * (0.9 + 0.04 * math.cos(i / 3))) for i, v in enumerate(this_year)]
    hi = max(this_year) * 1.05
    bars = [{'h': round(v / hi * 100), 'd': i * 22} for i, v in enumerate(this_year)]
    ly_line, _ = _path(last_year, 300, 100, 0, hi)
    return {
        'kpis': [
            {'label': 'Room revenue', 'value': 'AED 4.82M', 'rows': [('Budget', '+6.4%', 92, True), ('Forecast', '+2.1%', 97, True), ('Last year', '+11.8%', 88, True)]},
            {'label': 'RevPAR', 'value': '612', 'rows': [('Budget', '+4.9%', 94, True), ('Forecast', '+1.6%', 98, True), ('Last year', '+9.7%', 90, True)]},
            {'label': 'Occupancy', 'value': '81.4%', 'rows': [('Budget', '+3.1 pts', 96, True), ('Forecast', '−0.4 pts', 100, False), ('Last year', '+5.2 pts', 93, True)]},
            {'label': 'ADR', 'value': '752', 'rows': [('Budget', '+0.8%', 99, True), ('Forecast', '+2.0%', 97, True), ('Last year', '+2.9%', 96, True)]},
        ],
        'bars': bars,
        'ly_line': ly_line,
        'properties': [('Marina Bay Hotel', 'Up to date', True), ('Old Town Suites', 'Up to date', True), ('Palm Grove Resort', '1 day behind', False)],
    }


def stay():
    # A month calendar of occupancy, Monday first; the 1st falls on a Thursday.
    occ = [72, 78, 91, 94, 76, 70, 74, 79, 83, 96, 98, 81, 75, 77, 80, 86, 97, 99, 84, 73, 76, 82, 88, 95, 97, 85, 78, 74, 79, 90, 93]
    cells = [None] * 3 + occ
    cells += [None] * (-len(cells) % 7)
    weeks = [cells[i:i + 7] for i in range(0, len(cells), 7)]
    day = 0
    out = []
    for week in weeks:
        row = []
        for v in week:
            if v is None:
                row.append(None)
            else:
                day += 1
                tone = 'bg-brand-700 text-white' if v >= 95 else 'bg-brand-500 text-white' if v >= 88 else 'bg-brand-300 text-brand-950' if v >= 80 else 'bg-brand-100 text-brand-900'
                row.append({'day': day, 'occ': v, 'tone': tone})
        out.append(row)
    nights = [('Thu 10', '96%', '1,012', '+8.1%'), ('Fri 11', '98%', '1,086', '+6.4%'), ('Sat 18', '99%', '1,140', '+12.0%'), ('Sun 26', '85%', '742', '−3.2%')]
    return {'weeks': out, 'nights': nights}


def booking():
    # Lead time buckets (share of room nights) and the pace curve: rooms on the books by days before arrival.
    lead = [('0–3', 14), ('4–7', 12), ('8–14', 17), ('15–30', 22), ('31–60', 19), ('61–90', 9), ('90+', 7)]
    top = max(v for _, v in lead)
    lead = [{'label': k, 'v': v, 'h': round(v / top * 100)} for k, v in lead]
    days = list(range(90, -1, -5))
    otb = [round(410 * (1 - math.exp(-(90 - d) / 38)) + 30) for d in days]
    ly = [round(v * (0.74 + 0.0021 * (90 - d))) for v, d in zip(otb, days)]
    hi = max(otb + ly) * 1.08
    otb_line, otb_area = _path(otb, 320, 120, 0, hi)
    ly_line, _ = _path(ly, 320, 120, 0, hi)
    return {'lead': lead, 'otb_line': otb_line, 'otb_area': otb_area, 'ly_line': ly_line,
            'channels': [('Direct web', 31), ('OTA', 28), ('GDS', 17), ('Wholesale', 14), ('Phone & e-mail', 10)]}


def mix():
    segments = [('Transient retail', 38, 'bg-brand-700'), ('Corporate negotiated', 21, 'bg-brand-500'),
                ('Group', 16, 'bg-brand-300'), ('Wholesale', 14, 'bg-sky'), ('Other', 11, 'bg-amber')]
    sources = [('BAR', 'Best available rate', '1,284', '781', '+4.2%'), ('CORP', 'Corporate negotiated', '702', '688', '+1.1%'),
               ('GRP', 'Group block', '540', '612', '−2.7%'), ('WHL', 'Wholesale', '468', '549', '+6.9%'),
               ('PKG', 'Package', '311', '864', '+3.5%')]
    return {'segments': segments, 'sources': sources}


def detail():
    rows = [('48213…', 'A. K.', '12 Dec', 3, 'DLXK', 'BAR', 'Transient retail', '2,412'),
            ('48219…', 'M. R.', '12 Dec', 1, 'STDQ', 'CORP', 'Corporate', '689'),
            ('48230…', 'S. H.', '13 Dec', 5, 'SUIT', 'PKG', 'Package', '6,840'),
            ('48244…', 'L. D.', '13 Dec', 2, 'DLXK', 'WHL', 'Wholesale', '1,120'),
            ('48251…', 'J. P.', '14 Dec', 4, 'STDT', 'GRP', 'Group', '2,288'),
            ('48266…', 'N. A.', '14 Dec', 2, 'DLXK', 'BAR', 'Transient retail', '1,604')]
    return {'rows': rows}


def forecast():
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    budget = [5.1, 5.4, 5.0, 4.2, 3.6, 2.9, 2.7, 2.8, 3.5, 4.4, 5.0, 5.6]
    actual = [5.3, 5.6, 5.2, 4.1, 3.8, 3.0, 2.9, 3.0, 3.6, 4.7, None, None]
    fcst = [None] * 9 + [4.7, 5.2, 5.9]
    hi = 6.4
    cols = []
    for i, m in enumerate(months):
        cols.append({'m': m, 'b': round(budget[i] / hi * 100), 'a': round(actual[i] / hi * 100) if actual[i] else None,
                     'f': round(fcst[i] / hi * 100) if fcst[i] else None, 'd': i * 40})
    return {'cols': cols}


def mappings():
    areas = [('Market codes', 96), ('Source codes', 91), ('Rate codes', 84), ('Packages', 100), ('Room types', 100), ('Channels', 88)]
    rows = [('CORPN', 'Corporate negotiated', 'COR', 'Corporate', True), ('BARFLEX', 'BAR flexible', 'BAR', 'Best available', True),
            ('HBDBL', 'Half board double', 'HB', 'Half board', True), ('WEDD24', 'Wedding Dec 24', None, None, False)]
    return {'areas': areas, 'rows': rows}


def data_health():
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    grid = [('Marina Bay Hotel', 'lllllll'), ('Old Town Suites', 'lllllll'), ('Palm Grove Resort', 'llllllt'),
            ('Desert Lodge', 'lllmlll'), ('City Centre Inn', 'lllllll')]
    tone = {'l': ('bg-good', 'Loaded'), 't': ('bg-amber', 'Late'), 'm': ('bg-bad', 'Missing')}
    rows = [{'name': n, 'cells': [tone[c] for c in s]} for n, s in grid]
    return {'days': days, 'rows': rows}


def access():
    users = [('Sara Haddad', 'SH', 'Owner', 'All properties', 'bg-brand-700 text-white'),
             ('Karim Mansour', 'KM', 'Admin', 'Dubai cluster · 4', 'bg-brand-500 text-white'),
             ('Léa Dubois', 'LD', 'Manager', 'Old Town Suites', 'bg-brand-100 text-brand-900'),
             ('Omar Nasser', 'ON', 'Viewer', 'Palm Grove Resort', 'bg-paper text-ink-2')]
    return {'users': users}


ALL = {'dashboard': dashboard, 'stay': stay, 'booking': booking, 'mix': mix, 'detail': detail, 'forecast': forecast,
       'mappings': mappings, 'data': data_health, 'access': access}
