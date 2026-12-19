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


def booking_insights():
    """How each segment books, as totals: no single reservation, guest or confirmation number is ever shown."""
    rows = [('Transient retail', 'Direct web', 2140, 2.4, 21, 212),
            ('Corporate', 'GDS', 1180, 1.8, 9, 188),
            ('Wholesale', 'Wholesale', 980, 5.2, 68, 151),
            ('Group', 'Phone & e-mail', 860, 3.0, 94, 171),
            ('Package', 'Direct web', 620, 4.1, 46, 264),
            ('Leisure OTA', 'OTA', 450, 2.2, 14, 205)]
    total = sum(r[2] for r in rows)
    top = max(r[2] for r in rows)
    return {'rows': [{'segment': seg, 'channel': ch, 'nights': f'{n:,}', 'share': round(n / total * 100), 'bar': round(n / top * 100),
                      'los': f'{los:.1f}', 'lead': lead, 'adr': adr, 'revenue': f'{n * adr / 1000:,.1f}k'}
                     for seg, ch, n, los, lead, adr in rows],
            'nights': f'{total:,}'}


def forecast():
    """AI forecast picture: one hotel's occupancy every night, Jan 2025 to Dec 2027. Dots are actual nights up to
    today (9 Dec 2026), the line and band are the forecast for the next 12 months, the dashed line is the trend.
    Fictional and seeded, so the page is the same on every load; the side figures are worked out from these numbers."""
    import datetime as dt
    import math
    import random
    rnd = random.Random(2026)
    first, today, last = dt.date(2025, 1, 1), dt.date(2026, 12, 9), dt.date(2027, 12, 31)
    n = (last - first).days + 1
    t0 = (today - first).days
    week = [-4, -1, 1, 4, 8, 7, -7]                       # Mon..Sun lift, points of occupancy
    events = {(12, 30): 9, (12, 31): 18, (1, 1): 8}      # New Year
    for day in range(10, 15):
        events[(2, day)] = 13                             # trade fair, second week of February
    W, H, top = 600.0, 170.0, 10.0

    def occ(i, noise=True):
        d = first + dt.timedelta(days=i)
        doy = d.timetuple().tm_yday
        a = 2 * math.pi * (doy - 15) / 365.25
        v = 66 + 3 * i / 365.25 + 12 * math.cos(a) + 4 * math.cos(2 * a) + week[d.weekday()] + events.get((d.month, d.day), 0)
        if noise:
            v += rnd.gauss(0, 3.2)
        return max(25.0, min(99.0, v))

    def x(i):
        return round(i / (n - 1) * W, 1)

    def y(v):
        return round(H - v / 100 * (H - top), 1)

    actual = [occ(i) for i in range(t0)]
    fc = [occ(i, noise=False) for i in range(t0, n)]
    dots = ''.join('M%s %sh0' % (x(i), y(v)) for i, v in enumerate(actual))
    jitter = random.Random(9)                                                      # small night-to-night difference, so the dots don't line up in rows
    fc_dots = ''.join('M%s %sh0' % (x(t0 + k), y(v + jitter.gauss(0, 1.6))) for k, v in enumerate(fc))   # one dot per night, like the actuals
    smooth = [sum(fc[max(0, k - 3):k + 4]) / len(fc[max(0, k - 3):k + 4]) for k in range(len(fc))]  # 7-night average for the range
    step = list(range(0, len(fc), 4)) + [len(fc) - 1]
    width = [9 + 5 * k / len(fc) for k in range(len(fc))]                    # the range widens further out
    upper = ['%s %s' % (x(t0 + k), y(min(100, smooth[k] + width[k]))) for k in step]
    lower = ['%s %s' % (x(t0 + k), y(max(0, smooth[k] - width[k]))) for k in reversed(step)]
    band = 'M' + ' L'.join(upper + lower) + ' Z'
    upper_line, lower_line = 'M' + ' L'.join(upper), 'M' + ' L'.join(lower)
    trend = 'M0 %s L%s %s' % (y(66 + 0), W, y(66 + 3 * (n - 1) / 365.25 + 0))
    event_x = [x((dt.date(yr, mo, dd) - first).days) for yr in (2025, 2026, 2027) for mo, dd in ((2, 12), (12, 31))]
    ticks = [(round((dt.date(yr, mo, 1) - first).days / (n - 1) * 100, 2), '%s %s' % (dt.date(yr, mo, 1).strftime('%b'), yr))
             for yr in (2025, 2026, 2027) for mo in (1, 7)]
    by_day = [[] for _ in range(7)]
    for i, v in enumerate(actual):
        by_day[(first + dt.timedelta(days=i)).weekday()].append(v)
    avg = [sum(b) / len(b) for b in by_day]
    names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    lo, hi = min(avg), max(avg)
    days = [{'d': names[k], 'v': round(v), 'h': round(30 + 70 * (v - lo) / (hi - lo)), 'top': v == hi, 'dl': k * 60} for k, v in enumerate(avg)]
    grid = [('%d%%' % g, round(y(g) / H * 100, 1)) for g in (25, 50, 75, 100)]
    return {'grid': grid, 'dots': dots, 'fc_dots': fc_dots, 'upper': upper_line, 'lower': lower_line, 'band': band, 'trend': trend, 'events': event_x, 'ticks': ticks,
            'today': round(t0 / (n - 1) * 100, 2), 'days': days, 'busiest': names[avg.index(hi)],
            'weekend_lift': round(hi - lo)}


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


def ai_chat():
    """Three AI Insights conversations, as the portal's /insights page shows them: the question, the data tools the
    model called (the portal's five tools: performance, breakdown, on the books, recommendations, chart), the answer,
    a table and a chart. Figures are fictional but add up (pace % and segment totals)."""
    pace_rows = [('Jan 2027', 3020, 2850, 84), ('Feb 2027', 2560, 2530, 61), ('Mar 2027', 2140, 2410, 22)]
    top = 3200
    pace = {
        'question': 'How are the next 3 months pacing against same time last year?',
        'steps': [('On the books', 'Marina Bay Hotel · Jan to Mar 2027 · by month'),
                  ('On the books', 'Marina Bay Hotel · March 2027 · by segment'),
                  ('Chart', 'On the books against same time last year')],
        'answer': ['January and February are ahead of last year. March is behind: ',
                   '2,140 room nights on the books against 2,410', ' at this point last year (−11%). Most of the gap is ',
                   'Corporate, 190 nights behind', '. Leisure is level.'],
        'head': ['Month', 'On the books', 'STLY', 'vs STLY', 'Pickup 7d'],
        'rows': [{'cells': [m, f'{otb:,}', f'{ly:,}', f'{(otb / ly - 1) * 100:+.1f}%'.replace('-', '−'), f'+{p}'], 'neg': otb < ly, 'vs': 3}
                 for m, otb, ly, p in pace_rows],
        'bars': [{'label': m[:3], 'a': round(otb / top * 100), 'b': round(ly / top * 100), 'd': i * 120}
                 for i, (m, otb, ly, _p) in enumerate(pace_rows)],
        'legend': ('On the books', 'Same time last year'),
        'calc': '3 steps · 1.8 s',
    }
    seg_rows = [('Leisure transient', 6.84, 9.4, 312), ('Corporate', 3.12, -7.5, 268), ('Groups', 2.47, 18.2, 241),
                ('Wholesale', 1.58, 3.1, 198), ('Other', 0.61, 1.0, 225)]
    segments = {
        'question': 'Which segments drove revenue this year to date?',
        'steps': [('Breakdown', 'Room revenue by segment · year to date · against last year'),
                  ('Chart', 'Revenue by segment')],
        'answer': ['Leisure transient brought the most revenue, ', 'USD 6.84M, up 9.4%', ' on last year. Groups grew fastest (',
                   '+18.2%', '). Corporate is the only segment behind, down 7.5%, mostly on fewer room nights; its rate held.'],
        'head': ['Segment', 'Revenue (USD)', 'vs LY', 'ADR'],
        'rows': [{'cells': [n, f'{v:.2f}M', f'{c:+.1f}%'.replace('-', '−'), f'{adr}'], 'neg': c < 0, 'vs': 2} for n, v, c, adr in seg_rows],
        'hbars': [{'label': n, 'w': round(v / 6.84 * 100), 'd': i * 110} for i, (n, v, _c, _a) in enumerate(seg_rows)],
        'calc': '2 steps · 1.1 s',
    }
    focus = {
        'question': 'What should I focus on this week?',
        'steps': [('Recommendations', 'Open findings · Marina Bay Hotel'),
                  ('Performance', 'Next 30 days against last year')],
        'answer': ['Three things, most urgent first. The next 30 days are ', '78% booked, 4 points ahead', ' of last year.'],
        'todo': [('High', 'Raise rates on Fri 14 to Sun 16 Feb', '88% booked, 31% ahead of last year.'),
                  ('High', 'Help Tue 4 to Thu 6 Mar', '22% behind last year. Corporate is most of the gap.'),
                  ('Medium', 'Check this week\'s cancellations', '214 room nights, 1.7 times a usual week (126).')],
        'calc': '2 steps · 0.9 s',
    }
    # Forecast for the next three months: the AI Agent reads the system (machine-learning) forecast and the budget through
    # the performance tool. Room nights continue the pace example (forecast above what is on the books). 122 rooms.
    rooms = 122
    fc_rows = [('Jan 2027', 31, 3190, 252, 770), ('Feb 2027', 28, 2780, 248, 660), ('Mar 2027', 31, 2450, 231, 610)]
    fc = [(m, rn, rn / (rooms * days) * 100, adr, rn * adr / 1000, bud) for m, days, rn, adr, bud in fc_rows]
    fc_rn = sum(r[1] for r in fc)
    fc_rev = sum(r[4] for r in fc)
    fc_bud = sum(r[5] for r in fc)
    pct = lambda a, b: f'{(a / b - 1) * 100:+.1f}%'.replace('-', '−')
    top_rev = max(max(r[4], r[5]) for r in fc) * 1.08
    forecast_ = {
        'question': 'Forecast the next three months for me.',
        'steps': [('Performance', 'Marina Bay Hotel · Jan to Mar 2027 · system forecast and budget'),
                  ('On the books', 'Marina Bay Hotel · Jan to Mar 2027 · by month'),
                  ('Chart', 'Forecast against budget')],
        'answer': ['The system forecast expects ', f'{fc_rn:,} room nights and USD {fc_rev / 1000:.2f}M', ' in room revenue over the next three months, ',
                   f'{pct(fc_rev, fc_bud)} against budget', f'. January and February are ahead. March is the weak month: {fc[2][2]:.0f}% occupancy, '
                   f'{pct(fc[2][4], fc[2][5]).lstrip("−")} below its budget.'],
        'head': ['Month', 'Nights', 'Occ', 'ADR', 'Revenue', 'vs budget'],
        'rows': [{'cells': [m, f'{rn:,}', f'{occ:.0f}%', f'{adr}', f'{rev:,.0f}K', pct(rev, bud)], 'neg': rev < bud, 'vs': 5}
                 for m, rn, occ, adr, rev, bud in fc],
        'bars': [{'label': m[:3], 'a': round(rev / top_rev * 100), 'b': round(bud / top_rev * 100), 'd': i * 120}
                 for i, (m, _rn, _o, _a, rev, bud) in enumerate(fc)],
        'legend': ('Forecast', 'Budget'),
        'calc': '3 steps · 1.6 s',
    }
    # Will we achieve this month's forecast? Business date 18 Dec: actual to date + on the books for the rest of the month,
    # against the forecast, and how much last year picked up on the same remaining dates.
    target, actual, otb, adr_now, ly_pickup = 1120, 610, 455, 262, 260
    gap = target - actual - otb
    gap_rn = round(gap * 1000 / adr_now, -1)
    month = {
        'question': 'Will we achieve the forecast this month?',
        'steps': [('Performance', 'Marina Bay Hotel · December 2026 · month to date and forecast'),
                  ('On the books', 'Marina Bay Hotel · 19 to 31 Dec · pickup last 7 days'),
                  ('Performance', 'December 2025 · same dates last year')],
        'answer': ['Very likely, if the last two weeks pick up like last year. ', f'USD {actual + otb:,}K is already secured',
                   f', {(actual + otb) / target * 100:.0f}% of the USD {target / 1000:.2f}M forecast. The gap is ',
                   f'USD {gap}K, about {gap_rn:,.0f} room nights', f' at today\'s ADR of USD {adr_now}. Last year the same dates picked up '
                   f'{ly_pickup} room nights in the final 13 days.'],
        'head': ['December', 'USD', 'Share'],
        'rows': [{'cells': [label, f'{v:,}K', f'{v / target * 100:.0f}%'], 'neg': neg, 'vs': 2 if neg else -1}
                 for label, v, neg in (('Actual, 1 to 18 Dec', actual, False), ('On the books, 19 to 31 Dec', otb, False),
                                       ('Still to find', gap, True), ('Forecast', target, False))],
        'stack': [{'label': 'Actual', 'w': round(actual / target * 100, 1), 'tone': 'bg-brand-700'},
                  {'label': 'On the books', 'w': round(otb / target * 100, 1), 'tone': 'bg-brand-400'},
                  {'label': 'Still to find', 'w': round(gap / target * 100, 1), 'tone': 'gap'}],
        'calc': '3 steps · 1.4 s',
    }
    return {'pace': pace, 'segments': segments, 'focus': focus, 'forecast': forecast_, 'month': month}


def presentations():
    """The deck builder: slide library, the user's deck, and the slide on screen (dashboard top cards)."""
    library = ['Dashboard · top cards', 'Open recommendations', 'Topline · key figures', 'Segmentation · top segments',
               'Booking pace · key figures', 'Channels · top sources']
    deck = [('Dashboard · top cards', True), ('Open recommendations', False), ('Segmentation · top segments', False)]
    kpis = [('Room revenue', 'USD 4.28M', '+6.1% vs budget'), ('Room nights', '17,617', '+3.4% vs LY'),
            ('ADR', 'USD 243', '+2.6% vs LY')]
    bars = [{'m': m, 'a': a, 'b': b, 'd': i * 90} for i, (m, a, b) in
            enumerate([('Jul', 62, 58), ('Aug', 66, 61), ('Sep', 71, 69), ('Oct', 84, 78), ('Nov', 92, 85), ('Dec', 88, 90)])]
    return {'library': library, 'deck': deck, 'kpis': kpis, 'bars': bars}


def meetings():
    """One meeting's minutes and the activities list it feeds (portal: /strategies, Activities and Meeting minutes)."""
    points = [('Segment', 'Corporate', 'March corporate pace 25% behind last year.'),
              ('Channel', 'Wholesale', 'Wholesale cancellations doubled last week.'),
              ('Account', 'Northwind Airways', 'Contract renewal due before April.')]
    actions = [(True, 'Corporate', 'Call top 5 corporate accounts about March', 'Lina H.', 'Done 16 Dec', 'done'),
               (False, 'Wholesale', 'Review non-refundable mix with the channel manager', 'Omar K.', 'Before next meeting', 'open'),
               (False, 'Northwind Airways', 'Send renewal proposal with 2027 rates', 'Sara M.', '20 Dec', 'open'),
               (False, 'Leisure', 'Launch 3-night offer for 4 to 6 March', 'Omar K.', '15 Dec', 'late')]
    board = [('Lina H.', 92), ('Sara M.', 81), ('Omar K.', 64)]
    return {'points': points, 'actions': actions, 'board': board}


def strategies():
    """Strategy cards as the team types them: statement, tag, owner, target, dates, status, progress."""
    cards = [('Win back corporate demand for Q1', 'Segment · Corporate', 'Lina H.',
              'Corporate room nights back to last year by March', 'Jan to Mar 2027', 'In progress', 45),
             ('Grow direct bookings', 'Channel · Brand website', 'Omar K.',
              'Direct share from 18% to 24% of room revenue', 'Jan to Jun 2027', 'In progress', 30),
             ('Renew key airline contract', 'Account · Northwind Airways', 'Sara M.',
              'Signed before April at 2027 rates', 'Dec 2026 to Mar 2027', 'Not started', 0)]
    return {'cards': cards}


ALL = {'dashboard': dashboard, 'stay': stay, 'booking': booking, 'mix': mix, 'booking_insights': booking_insights, 'forecast': forecast,
       'mappings': mappings, 'data': data_health, 'access': access, 'insights': insights, 'ai_chat': ai_chat,
       'ai_pace': lambda: ai_chat()['pace'], 'ai_segments': lambda: ai_chat()['segments'],
       'ai_focus': lambda: ai_chat()['focus'], 'ai_forecast': lambda: ai_chat()['forecast'],
       'ai_month': lambda: ai_chat()['month'], 'presentations': presentations, 'meetings': meetings, 'strategies': strategies}
