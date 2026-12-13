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


def _kpi_rows(actual, comps, kind):
    """(label, change, bar %, good) against budget, forecast and last year. Occupancy changes are points, the rest %."""
    rows = []
    for label, comp in comps:
        if kind == 'pts':
            diff = (actual - comp) * 100
            text = f'{diff:+.1f} pts'
        else:
            diff = (actual / comp - 1) * 100
            text = f'{diff:+.1f}%'
        good = diff >= 0
        bar = round(min(comp / actual, 1) * 100) if good else 100
        rows.append((label, text.replace('-', '\u2212'), bar, good))
    return rows


def dashboard():
    """This month for 3 properties (600 rooms, 30 days). Every figure comes from occupancy and ADR:
    RevPAR = occupancy x ADR, and room revenue = RevPAR x available rooms, so revenue and RevPAR move by the same %."""
    available = 600 * 30
    occ, adr = 0.814, 205.0
    comps = {'Budget': (0.783, 203.4), 'Forecast': (0.818, 201.0), 'Last year': (0.762, 199.2)}
    revpar = occ * adr
    revenue = revpar * available
    revpar_of = {k: o * a for k, (o, a) in comps.items()}
    kpis = [
        {'label': 'Room revenue', 'value': f'USD {revenue / 1e6:.2f}M',
         'rows': _kpi_rows(revenue, [(k, v * available) for k, v in revpar_of.items()], '%')},
        {'label': 'RevPAR', 'value': f'{revpar:,.0f}', 'rows': _kpi_rows(revpar, list(revpar_of.items()), '%')},
        {'label': 'Occupancy', 'value': f'{occ * 100:.1f}%', 'rows': _kpi_rows(occ, [(k, o) for k, (o, _a) in comps.items()], 'pts')},
        {'label': 'ADR', 'value': f'{adr:,.0f}', 'rows': _kpi_rows(adr, [(k, a) for k, (_o, a) in comps.items()], '%')},
    ]
    # 30 days of room revenue this year and last year, weekends higher; last year lower by the same ratio as the cards.
    this_year = [round(118 + 34 * math.sin(i / 2.1) + (26 if i % 7 in (4, 5) else 0) + i * 1.2) for i in range(30)]
    ly_ratio = revpar_of['Last year'] / revpar
    last_year = [round(v * (ly_ratio + 0.04 * math.cos(i / 3))) for i, v in enumerate(this_year)]
    hi = max(this_year) * 1.05
    bars = [{'h': round(v / hi * 100), 'd': i * 22} for i, v in enumerate(this_year)]
    ly_line, _ = _path(last_year, 300, 100, 0, hi)
    return {
        'kpis': kpis,
        'bars': bars,
        'ly_line': ly_line,
        'properties': [('Marina Bay Hotel', 'Up to date', True), ('Old Town Suites', 'Up to date', True), ('Palm Grove Resort', '1 day behind', False)],
    }


WEEKDAY_NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']


def stay():
    """One month at Marina Bay Hotel (250 rooms). Monday first; the 1st falls on a Thursday."""
    rooms, first_weekday = 250, 3
    occ = [72, 78, 91, 94, 76, 70, 74, 79, 83, 96, 98, 81, 75, 77, 80, 86, 97, 99, 84, 73, 76, 82, 88, 95, 97, 85, 78, 74, 79, 90, 93]
    cells = [None] * first_weekday + occ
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

    def label(d):
        return f'{WEEKDAY_NAMES[(first_weekday + d - 1) % 7]} {d}'
    # ADR per night in USD: busier nights sell higher.
    watch = [(10, 276, '+8.1%'), (11, 296, '+6.4%'), (18, 311, '+12.0%'), (26, 202, '\u22123.2%')]
    nights = [(label(d), f'{occ[d - 1]}%', f'{a:,}', v) for d, a, v in watch]
    sold = sum(round(rooms * o / 100) for o in occ)
    month_adr = 214.0
    month_occ = sold / (rooms * len(occ))
    return {'weeks': out, 'nights': nights, 'room_nights': f'{sold:,}', 'adr': f'{month_adr:,.0f}',
            'occ': f'{month_occ * 100:.1f}%', 'revpar': f'{month_occ * month_adr:,.0f}'}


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
    sources = [('BAR', 'Best available rate', '1,284', '213', '+4.2%'), ('CORP', 'Corporate negotiated', '702', '187', '+1.1%'),
               ('GRP', 'Group block', '540', '167', '−2.7%'), ('WHL', 'Wholesale', '468', '149', '+6.9%'),
               ('PKG', 'Package', '311', '235', '+3.5%')]
    return {'segments': segments, 'sources': sources}


def detail():
    rows = [('48213…', 'A. K.', '12 Dec', 3, 'DLXK', 'BAR', 'Transient retail', '657'),
            ('48219…', 'M. R.', '12 Dec', 1, 'STDQ', 'CORP', 'Corporate', '188'),
            ('48230…', 'S. H.', '13 Dec', 5, 'SUIT', 'PKG', 'Package', '1,860'),
            ('48244…', 'L. D.', '13 Dec', 2, 'DLXK', 'WHL', 'Wholesale', '304'),
            ('48251…', 'J. P.', '14 Dec', 4, 'STDT', 'GRP', 'Group', '624'),
            ('48266…', 'N. A.', '14 Dec', 2, 'DLXK', 'BAR', 'Transient retail', '436')]
    return {'rows': rows}


def forecast():
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    # USD M per month
    budget = [1.39, 1.47, 1.36, 1.14, 0.98, 0.79, 0.74, 0.76, 0.95, 1.20, 1.36, 1.52]
    actual = [1.44, 1.52, 1.42, 1.12, 1.03, 0.82, 0.79, 0.82, 0.98, 1.28, None, None]
    fcst = [None] * 9 + [1.28, 1.42, 1.61]
    hi = 1.75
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


def insights():
    """Findings as the portal's Recommendations page lists them: kind, severity, area, title, action, figures."""
    findings = [
        ('Recommendation', 'High', 'Pricing', 'Fri 14 to Sun 16 Feb are 88% booked, 31% ahead of last year',
         'Raise the BAR on these nights and add a 2-night minimum on Saturday.', [('On the books', '88%'), ('vs LY', '+31%')]),
        ('Alert', 'High', 'Demand', 'Tue 4 to Thu 6 Mar are 22% behind last year',
         'Open a 3-night offer and push it to your best-producing channels.', [('Occupancy', '41%'), ('vs LY', '-22%')]),
        ('Alert', 'Medium', 'Cancellations', 'Cancellations this week are 1.7× the usual',
         'Check the group blocks and the non-refundable mix.', [('Room nights', '214'), ('Usual', '126')]),
        ('Pattern', 'Low', 'Booking window', 'Guests book 6 days later than a year ago',
         'Hold rates longer on short lead times.', [('Now', '18 days'), ('Last year', '24 days')]),
    ]
    tone = {'Alert': 'bg-[#FDF3EF] text-[#8E2F1F]', 'Recommendation': 'bg-brand-100 text-brand-900', 'Pattern': 'bg-paper text-ink-2'}
    rows = [{'kind': k, 'severity': s, 'area': a, 'title': t, 'action': act, 'metrics': m, 'tone': tone[k]}
            for k, s, a, t, act, m in findings]
    return {'findings': rows, 'counts': [('Alerts', 2), ('Recommendation', 1), ('Pattern', 1)]}


ALL = {'dashboard': dashboard, 'stay': stay, 'booking': booking, 'mix': mix, 'detail': detail, 'forecast': forecast,
       'mappings': mappings, 'data': data_health, 'access': access, 'insights': insights}
