"""Animated report previews: a looping picture of each report, drawn in HTML/SVG (templates/visuals/report_preview.html).

Every number is fictional and comes from a random generator seeded with the report's slug, so each report always
shows the same picture and no two look alike. Never real client data.

SPEC gives each report a chart kind and, for kinds that list things, what they list (dimension). Kinds:
  trend     KPI tiles and a line drawing itself (this year against last year)
  bars      bars growing against a target line, by month
  pickup    bars by stay date, up and down from a zero line
  heatmap   a grid of cells lighting up
  ranking   horizontal bars, ranked
  movers    bars to the left (down) and right (up) of a centre line
  mix       a stacked bar per month with a legend
  calendar  a month of days coloured by level, with event dots
  table     rows sliding in with a status pill
  funnel    steps narrowing from first to last
  gauge     rings filling to a percentage
  timeline  items appearing one by one with owner and status
"""
import hashlib
import math
import random

NAMES = {
    'hotels': ['Marina Bay Hotel', 'Old Town Suites', 'Palm Grove Resort', 'Harbour View', 'Desert Rose Inn', 'City Centre Hotel'],
    'segments': ['Corporate', 'Leisure', 'Groups', 'Meetings & events', 'Wholesale', 'Long stay'],
    'channels': ['Brand website', 'Online agencies', 'GDS', 'Call centre', 'Wholesalers', 'Walk-in'],
    'sources': ['Website', 'Mobile app', 'Call centre', 'E-mail', 'Walk-in', 'Travel agent'],
    'accounts': ['Atlas Logistics', 'Meridian Bank', 'Northwind Travel', 'Orion Pharma', 'Cedar Consulting', 'Summit Events'],
    'agencies': ['Globe Travel', 'BizTrip TMC', 'Sunway Holidays', 'Prime Journeys', 'Falcon Tours', 'Atlas Travel'],
    'markets': ['United Kingdom', 'Saudi Arabia', 'Germany', 'India', 'United States', 'China'],
    'cities': ['London', 'Riyadh', 'Mumbai', 'Berlin', 'Cairo', 'Paris'],
    'departments': ['Rooms', 'Food & beverage', 'Spa', 'Banqueting', 'Parking', 'Other'],
    'roomtypes': ['Deluxe King', 'Deluxe Twin', 'Club Room', 'Junior Suite', 'Family Room', 'Suite'],
    'campaigns': ['Summer escape', 'City break', 'Early booker', 'Members only', 'Spa retreat', 'Winter sun'],
    'packages': ['Bed & breakfast', 'Half board', 'Romance package', 'Family fun', 'Spa escape', 'Stay 3, pay 2'],
    'plans': ['Flexible rate', 'Advance purchase', 'Corporate', 'Package rate', 'Member rate', 'Non-refundable'],
    'tiers': ['Platinum', 'Gold', 'Silver', 'Member', 'Non-member'],
    'buckets': ['Current', '30 days', '60 days', '90 days', 'Over 90'],
    'reasons': ['Change of plans', 'Found a lower price', 'Trip cancelled', 'Date change', 'Duplicate booking', 'Other'],
    'events': ['Sales conference', 'Wedding reception', 'Product launch', 'Medical congress', 'Gala dinner', 'Board retreat'],
    'audiences': ['Lapsed guests', 'Top spenders', 'Families', 'Loyal UK guests', 'Weekend couples', 'Long stays'],
    'purposes': ['Business', 'Leisure', 'Events', 'Long stay', 'Transit'],
    'profiles': ['Couples', 'Solo', 'Families', 'Friends', 'Business teams'],
    'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    'competitors': ['Your hotel', 'Competitor A', 'Competitor B', 'Competitor C', 'Competitor D', 'Competitor E'],
}

TIMELINES = {
    'meetings': ['Raise weekend rates in March', 'Call top 10 accounts', 'Launch early-booker offer', 'Review group ceiling', 'Update forecast for Q3'],
    'strategies': ['Grow direct share to 35%', 'Win back corporate midweek', 'Lift F&B capture', 'Fill Sunday nights', 'Lead MPI in summer'],
    'activities': ['Sales trip to Riyadh', 'E-mail to past guests', 'Agency fam trip', 'Wedding fair stand', 'LinkedIn campaign'],
    'pricing': ['+8% on 14 to 16 Mar', 'Close discount on Fri', '−5% Sunday nights', '+12% suites, event week', 'Open member rate'],
    'blocks': ['Block created: 40 rooms', 'Rooms added: +10', 'Rooming list received', 'Cut-off extended 3 days', 'Released 6 rooms'],
}

PEOPLE = ['Sara K.', 'Omar H.', 'Lina M.', 'James R.', 'Nadia F.']

# report slug: 'kind' or 'kind:dimension'
SPEC = {
    'executive-revenue-summary': 'trend', 'daily-flash': 'pickup', 'actual-vs-budget': 'bars', 'ytd-performance': 'bars',
    'monthly-profitability': 'mix:departments', 'portfolio-leaderboard': 'ranking:hotels', 'constant-currency-view': 'trend',
    'week-in-review': 'trend', 'next-90-days': 'pickup', 'hot-cold-dates': 'calendar', 'segment-channel-movers': 'movers:segments',
    'accounts-groups-update': 'table:accounts', 'forecast-change-log': 'movers:months', 'pricing-actions-review': 'timeline:pricing',
    'meeting-minutes': 'timeline:meetings', 'strategies': 'timeline:strategies', 'activities': 'timeline:activities',
    'owner-monthly-pack': 'trend', 'owner-scorecard': 'gauge', 'owner-outlook': 'bars', 'owner-portfolio-summary': 'ranking:hotels',
    'owner-business-mix-review': 'mix:segments',
    'market-share-str': 'trend', 'market-share-goals': 'gauge', 'fair-share-opportunity': 'bars', 'demand-360': 'trend',
    'comp-set-forward-pace': 'trend', 'channel-share-vs-market': 'ranking:channels', 'segment-share-vs-market': 'ranking:segments',
    'source-market-share': 'ranking:markets', 'rate-position-vs-compset': 'table:competitors', 'reputation-vs-compset': 'ranking:competitors',
    'booking-pickup': 'pickup', 'pace-analysis': 'trend', 'on-the-books-time-machine': 'trend', 'booking-heatmap': 'heatmap',
    'lead-time-analysis': 'bars', 'length-of-stay-patterns': 'heatmap',
    'daily-forecast': 'pickup', 'monthly-forecast': 'bars', 'system-vs-team-forecast': 'trend', 'forecast-accuracy': 'gauge',
    'budget-tracker': 'bars', 'events-impact': 'calendar',
    'gop-flow-through': 'bars', 'departmental-pl': 'table:departments', 'cost-per-occupied-room': 'ranking:hotels',
    'channel-net-revenue': 'ranking:channels', 'segment-profitability': 'ranking:segments', 'cost-variance': 'movers:departments',
    'ar-ageing': 'mix:buckets', 'days-sales-outstanding': 'trend', 'deposits-prepayments': 'table:events',
    'payment-mix': 'mix:channels', 'credit-exposure': 'table:accounts',
    'segment-mix-analysis': 'mix:segments', 'segment-adr-revenue': 'ranking:segments', 'rate-code-performance': 'ranking:plans',
    'purpose-of-stay': 'mix:purposes', 'mix-shift': 'mix:segments',
    'channel-contribution': 'mix:channels', 'direct-vs-ota-performance': 'trend', 'channel-cost-of-acquisition': 'ranking:channels',
    'booking-source-origin': 'ranking:sources', 'channel-shift': 'movers:channels',
    'brand-website-performance': 'funnel', 'digital-campaign-roi': 'ranking:campaigns', 'paid-search-metasearch': 'bars',
    'offers-promotions-performance': 'ranking:campaigns', 'email-crm-campaigns': 'funnel', 'audience-builder': 'table:audiences',
    'social-media-performance': 'trend', 'marketing-attribution': 'funnel',
    'top-account-production': 'ranking:accounts', 'corporate-account-performance': 'table:accounts',
    'negotiated-rate-usage': 'gauge', 'agency-tmc-production': 'ranking:agencies', 'industry-insights': 'mix:segments',
    'account-growth-churn': 'movers:accounts',
    'guest-profile': 'mix:profiles', 'repeat-guests': 'trend', 'guest-lifetime-value': 'bars', 'family-travel': 'bars',
    'loyalty-contribution': 'mix:tiers', 'tier-behaviour': 'table:tiers', 'members-at-risk': 'table:tiers',
    'redemptions': 'heatmap', 'redemption-impact': 'bars',
    'online-reputation': 'trend', 'quality-audit': 'gauge', 'brand-standard-audit': 'table:hotels',
    'energy-per-occupied-room': 'ranking:hotels', 'water-waste': 'bars', 'carbon-footprint': 'trend', 'esg-scorecard': 'gauge',
    'geo-source-performance': 'ranking:markets', 'nationality-residency-mix': 'heatmap', 'feeder-cities': 'ranking:cities',
    'source-market-trends': 'movers:markets',
    'inventory-status': 'heatmap', 'room-type-performance': 'ranking:roomtypes', 'premium-rooms-performance': 'gauge',
    'rooms-sold-vs-upgrade': 'heatmap', 'upgrades-upsell': 'bars', 'sell-out-sequence': 'heatmap',
    'occupancy-per-room': 'mix:profiles', 'out-of-order-impact': 'pickup', 'day-use': 'bars',
    'daily-workload': 'bars', 'out-of-order-rooms': 'table:roomtypes', 'room-turnaround': 'trend',
    'maintenance-impact': 'calendar', 'early-late-checks': 'bars',
    'labour-cost-ratio': 'ranking:departments', 'hours-per-occupied-room': 'trend', 'staffing-vs-demand': 'bars',
    'overtime-agency': 'bars',
    'smart-pricing': 'table:roomtypes', 'rate-parity': 'heatmap', 'bar-rate-position': 'trend', 'price-response': 'trend',
    'displacement-analysis': 'bars',
    'group-pace': 'bars', 'cutoff-watch': 'table:events', 'group-vs-transient': 'mix:segments', 'block-history': 'timeline:blocks',
    'event-pipeline': 'funnel', 'function-space-utilisation': 'heatmap', 'catering-banquet-revenue': 'bars',
    'total-event-value': 'ranking:events', 'event-type-mix': 'mix:events', 'lost-event-business': 'ranking:reasons',
    'cancellation-analysis': 'bars', 'cancellation-reasons': 'ranking:reasons', 'no-show-report': 'trend', 'wash-analysis': 'bars',
    'guarantee-risk': 'ranking:plans',
    'package-performance': 'ranking:packages', 'fnb-capture': 'gauge', 'spend-per-stay': 'bars',
    'demand-trends': 'calendar', 'supply-availability': 'bars', 'market-share-benchmark': 'ranking:hotels',
}

# How a measure is written as a KPI value: (low, high, format)
_KPI = {
    'occupancy': (68, 94, '{:.1f}%'), 'adr': (410, 980, '{:,.0f}'), 'revpar': (300, 820, '{:,.0f}'),
    'trevpar': (420, 1100, '{:,.0f}'), 'room_nights': (8000, 26000, '{:,.0f}'), 'mpi': (92, 118, '{:.1f}'),
    'ari': (94, 112, '{:.1f}'), 'rgi': (95, 121, '{:.1f}'), 'review_score': (8.1, 9.4, '{:.1f}'),
    'dso': (24, 52, '{:.0f} days'), 'repeat_rate': (18, 41, '{:.0f}%'), 'conversion': (1.8, 4.6, '{:.1f}%'),
    'hpor': (2.1, 3.6, '{:.2f} h'), 'turnaround': (28, 55, '{:.0f} min'), 'carbon': (14, 31, '{:.1f} kg'),
    'no_show_rate': (1.2, 4.8, '{:.1f}%'), 'cancellation_rate': (9, 26, '{:.1f}%'), 'lead_time': (12, 64, '{:.0f} days'),
    'los': (1.8, 4.2, '{:.1f} nights'), 'forecast_error': (2.1, 7.9, '{:.1f}%'), 'reach': (40, 260, '{:.0f}k'),
    'pickup': (120, 890, '+{:,.0f}'), 'otb': (5200, 18000, '{:,.0f}'), 'pace': (3, 14, '+{:.1f}%'),
}
_KPI_DEFAULT = [('room_revenue', 'Room revenue', (2.1, 6.8, '{:.2f}M')), ('occupancy', 'Occupancy', _KPI['occupancy']),
                ('adr', 'ADR', _KPI['adr']), ('revpar', 'RevPAR', _KPI['revpar'])]


def _rng(slug):
    return random.Random(int(hashlib.md5(slug.encode()).hexdigest()[:12], 16))


def _line(values, w=320, h=110, pad=8):
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    step = w / (len(values) - 1)
    pts = [(round(i * step, 1), round(h - pad - (v - lo) / span * (h - 2 * pad), 1)) for i, v in enumerate(values)]
    return 'M' + ' L'.join(f'{x},{y}' for x, y in pts), pts


def _kpis(rnd, measures):
    from .glossary import GLOSSARY
    picked = [(k, GLOSSARY[k][0].split(' (')[0], _KPI[k]) for k in measures if k in _KPI][:4]
    for d in _KPI_DEFAULT:
        if len(picked) >= 4:
            break
        if d[0] not in {p[0] for p in picked}:
            picked.append(d)
    out = []
    for _k, label, (lo, hi, fmt) in picked[:4]:
        up = rnd.random() > 0.25
        out.append({'label': label, 'value': fmt.format(rnd.uniform(lo, hi)),
                    'delta': ('+' if up else '−') + f'{rnd.uniform(0.6, 9.8):.1f}%', 'up': up})
    return out


def build(slug, name, area_name, measures=()):
    """Everything report_preview.html needs for one report. Names are written in English, like every product picture."""
    from django.utils import translation
    with translation.override('en'):
        name, area_name = str(name), str(area_name)
    rnd = _rng(slug)
    kind, _, dim = SPEC.get(slug, 'trend').partition(':')
    pv = {'kind': kind, 'title': name, 'context': f'BI report · {area_name}', 'uid': slug.replace('-', '')[:16]}
    labels = NAMES.get(dim or 'hotels', NAMES['hotels'])

    if kind == 'trend':
        base = rnd.uniform(55, 75)
        ty = [base + 12 * math.sin(i / 1.7 + rnd.random()) + i * rnd.uniform(0.4, 1.4) for i in range(12)]
        ly = [v * rnd.uniform(0.82, 0.95) for v in ty]
        lo, hi = min(ly + ty), max(ly + ty)
        norm = lambda vs: [(v - lo) / ((hi - lo) or 1) * 100 for v in vs]  # noqa: E731
        pv['line'], pts = _line(norm(ty))
        pv['ly'], _ = _line(norm(ly))
        peak = max(range(12), key=lambda i: ty[i])
        x = pts[peak][0] / 320 * 100
        pv['tip'] = {'x': x, 'tx': min(80, max(20, x)), 'y': pts[peak][1] / 110 * 100, 'ty': max(22, pts[peak][1] / 110 * 100), 'label': NAMES['months'][peak],
                     'text': f'+{rnd.uniform(4, 15):.1f}% vs last year'}
        pv['kpis'] = _kpis(rnd, measures)
        pv['x'] = ['Jan', 'Mar', 'Jun', 'Sep', 'Dec']
    elif kind in ('bars', 'pickup'):
        n = 12 if kind == 'bars' else 21
        vals = [rnd.uniform(35, 95) for _ in range(n)]
        if kind == 'pickup':
            vals = [v - 30 if rnd.random() < 0.18 else v for v in vals]
            top = max(abs(v) for v in vals)
            pv['bars'] = [{'h': round(abs(v) / top * 100), 'neg': v < 0} for v in vals]
            pv['x'] = ['Today', '+7', '+14', '+21 nights']
            pv['tip'] = {'i': max(range(n), key=lambda i: vals[i]), 'text': f'+{rnd.randint(18, 64)} rooms since yesterday'}
        else:
            pv['bars'] = [{'h': round(v), 't': round(min(100, v * rnd.uniform(0.85, 1.18)))} for v in vals]
            pv['x'] = NAMES['months']
            i = max(range(n), key=lambda i: vals[i])
            pv['tip'] = {'i': i, 'text': f'{NAMES["months"][i]}: +{rnd.uniform(2, 12):.1f}% vs budget'}
        pv['kpis'] = _kpis(rnd, measures)[:3]
    elif kind == 'heatmap':
        rows, cols = 7, 14
        pv['rows'] = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'] if slug not in ('inventory-status', 'rooms-sold-vs-upgrade', 'sell-out-sequence', 'nationality-residency-mix') else (NAMES['markets'] + ['Other'] if slug == 'nationality-residency-mix' else NAMES['roomtypes'] + ['Standard'])
        pv['cells'] = [[{'v': min(4, max(0, int(rnd.gauss(2 + (c / cols) * 1.2 - (r == 6) * 0.8, 1.1)))), 'd': c * 55 + r * 35}
                        for c in range(cols)] for r in range(rows)]
        pv['cols'] = cols
        pv['tip'] = {'text': f'{rnd.randint(70, 99)}% · peak demand'}
    elif kind in ('ranking', 'movers'):
        k = min(6, len(labels))
        if kind == 'ranking':
            vals = sorted((rnd.uniform(30, 100) for _ in range(k)), reverse=True)
            pv['rows'] = [{'name': labels[i], 'w': round(v), 'value': f'{v * rnd.uniform(0.9, 1.1):.1f}'} for i, v in enumerate(vals)]
        else:
            names = labels if dim != 'months' else NAMES['months'][:6]
            vals = [rnd.uniform(-100, 100) for _ in range(k)]
            vals.sort(key=lambda v: -v)
            pv['rows'] = [{'name': names[i], 'w': round(abs(v) / 2), 'neg': v < 0,
                           'value': f'{"+" if v >= 0 else "−"}{abs(v) / 6:.1f}%'} for i, v in enumerate(vals)]
        pv['tip'] = {'text': 'Top performer' if kind == 'ranking' else 'Largest gain since last week'}
    elif kind == 'mix':
        k = min(5, len(labels))
        months = 6
        cols = []
        for _m in range(months):
            raw = [rnd.uniform(10, 40) for _ in range(k)]
            tot = sum(raw)
            cols.append([round(v / tot * 100, 1) for v in raw])
        pv['cols'] = cols
        pv['legend'] = labels[:k]
        pv['x'] = NAMES['months'][:months]
        pv['share'] = cols[-1]
        pv['tip'] = {'text': f'{labels[0]}: {cols[-1][0]:.0f}% of revenue'}
    elif kind == 'calendar':
        start = rnd.randint(0, 6)
        days = []
        for d in range(31):
            level = min(4, max(0, int(rnd.gauss(2.2, 1.2))))
            days.append({'n': d + 1, 'level': level, 'event': rnd.random() < 0.12})
        pv['blank'] = range(start)
        pv['days'] = days
        pv['tip'] = {'text': 'City marathon · compression'}
    elif kind == 'table':
        k = 5
        status = [('On track', 'ok'), ('At risk', 'warn'), ('Behind', 'bad')]
        pv['rows'] = []
        for i in range(k):
            s = status[0] if rnd.random() < 0.55 else rnd.choice(status[1:])
            pv['rows'].append({'name': labels[i % len(labels)], 'a': f'{rnd.randint(120, 2400):,}',
                               'b': f'{rnd.uniform(-12, 18):+.1f}%', 'status': s[0], 'tone': s[1]})
        pv['cols'] = ('Value', 'vs plan', 'Status')
        pv['tip'] = {'text': 'Needs a call this week'}
    elif kind == 'funnel':
        steps = {'brand-website-performance': ['Visits', 'Searches', 'Room selected', 'Details entered', 'Booked'],
                 'email-crm-campaigns': ['Sent', 'Delivered', 'Opened', 'Clicked', 'Stayed'],
                 'marketing-attribution': ['First touch', 'Return visit', 'Search', 'Offer viewed', 'Booked'],
                 'event-pipeline': ['Enquiries', 'Proposals', 'Tentative', 'Contracted', 'Definite']}.get(slug, ['Step 1', 'Step 2', 'Step 3', 'Step 4', 'Done'])
        v, rows = 100.0, []
        for s in steps:
            rows.append({'name': s, 'w': max(4, round(v)), 'value': f'{v:.0f}%', 'o': round(0.45 + 0.55 * v / 100, 2)})
            v *= rnd.uniform(0.38, 0.72)
        pv['rows'] = rows
        pv['tip'] = {'text': f'Conversion {rows[-1]["value"]}'}
    elif kind == 'gauge':
        names = {'owner-scorecard': ['RevPAR', 'GOP', 'Guest score'], 'market-share-goals': ['MPI goal', 'ARI goal', 'RGI goal'],
                 'forecast-accuracy': ['7 days out', '30 days out', '90 days out'], 'negotiated-rate-usage': ['Atlas Logistics', 'Meridian Bank', 'Orion Pharma'],
                 'quality-audit': ['Rooms', 'F&B', 'Front office'], 'esg-scorecard': ['Energy', 'Water', 'Waste'],
                 'premium-rooms-performance': ['Suites sold', 'Club sold', 'Given as upgrade'], 'fnb-capture': ['Breakfast', 'Dinner', 'Bar']}.get(slug, ['Target 1', 'Target 2', 'Target 3'])
        pv['rings'] = [{'name': n, 'pct': rnd.randint(58, 98)} for n in names]
        pv['kpis'] = _kpis(rnd, measures)[:2]
        pv['tip'] = {'text': 'On track'}
    elif kind == 'timeline':
        items = TIMELINES.get(dim, TIMELINES['meetings'])
        st = [('Done', 'ok'), ('In progress', 'warn'), ('Open', 'bad')]
        pv['rows'] = [{'date': f'{rnd.randint(1, 28)} {rnd.choice(NAMES["months"])}', 'title': t, 'owner': PEOPLE[i % 5],
                       'status': st[min(2, int(rnd.random() * 2.4))][0], 'tone': st[min(2, int(rnd.random() * 2.4))][1]}
                      for i, t in enumerate(items)]
        for r in pv['rows']:  # keep the pill colour in step with its text
            r['tone'] = {'Done': 'ok', 'In progress': 'warn', 'Open': 'bad'}[r['status']]
        pv['tip'] = {'text': 'Owner and deadline on every action'}
    return pv
