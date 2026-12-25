"""The portal's analyses, one page each under /analysis/<slug>/ (overview at /analysis/).

Each analysis here is a page that exists in the portal (Analysis menu): what it answers, its tabs, the measures it uses,
and a worked example on the fictional Marina Bay Hotel (250 rooms, USD), with an animated picture drawn from `pic`.
Every figure is fictional. Pictures and examples show totals only: no guest names, no single reservations.

label and short are translated with gettext (menus, overview, home); the page body in Arabic is in analyses_ar.py,
merged by localized(). The pictures stay in English, like every product picture. Plans: 'starter', 'essentials',
'professional' (the plan an analysis is first included in; Enterprise includes everything, and any analysis can be
added to any plan).
"""
import re

from django.utils.translation import gettext_lazy as _

PLAN_ORDER = ['starter', 'essentials', 'professional', 'enterprise']
PLAN_NAMES = {'starter': 'Starter', 'essentials': 'Essentials', 'professional': 'Professional', 'enterprise': 'Enterprise'}

# ------------------------------------------------------------------------------------------------ picture helpers
_NUM = re.compile(r'-?[\d,]+(?:\.\d+)?')


def _tone(text):
    """'+4%' is good, '−4%' is bad; a leading '!' turns it round (a higher cancellation rate is bad)."""
    flip = text.startswith('!')
    text = text.lstrip('!')
    if text[:1] == '+':
        cls = 'ui-down' if flip else 'ui-up'
    elif text[:1] in ('−', '-') and len(text) > 1 and (text[1].isdigit() or text[1] == '0'):
        cls = 'ui-up' if flip else 'ui-down'
    else:
        cls = ''
    return text, cls


def _kpi(label, value, delta, vs='vs STLY'):
    text, cls = _tone(delta)
    arrow = '▲' if text[:1] == '+' else '▼' if text[:1] in ('−', '-') else ''   # direction; the colour says good or bad
    return {'label': label, 'value': value, 'delta': text, 'cls': cls, 'arrow': arrow, 'vs': vs}


def _number(text):
    m = _NUM.search(text.replace('k', '').replace('M', ''))
    return abs(float(m.group().replace(',', ''))) if m else 0.0


def _table(label, cols, rows, bar=None, note=''):
    """rows: lists of strings. bar: index of the column drawn as a small bar next to its value."""
    top = (max((_number(r[bar]) for r in rows), default=1) or 1) if bar is not None else 1
    out = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            text, cls = _tone(c) if i else (c, '')
            cells.append({'t': text, 'c': cls, 'bar': round(_number(c) / top * 100) if i == bar else None})
        out.append(cells)
    return {'kind': 'table', 'label': label, 'cols': cols, 'rows': out, 'note': note}


def _bars(label, values, marks, x, tip, legend=('Picked up', 'STLY')):
    """Vertical bars (values) with a tick per bar (marks, e.g. STLY). tip: (bar index, text)."""
    hi = max(list(values) + [m for m in marks if m is not None]) * 1.08
    bars = [{'h': round(v / hi * 100), 't': round(m / hi * 100) if m is not None else None, 'd': i * 45}
            for i, (v, m) in enumerate(zip(values, marks))]
    return {'kind': 'bars', 'label': label, 'bars': bars, 'x': x, 'tip_i': tip[0], 'tip': tip[1], 'legend': legend}


def _hbars(label, rows, legend=('This year', 'STLY'), unit='%'):
    """Horizontal bars: (name, this year, comparison, value text)."""
    hi = max(max(r[1], r[2]) for r in rows) * 1.05
    return {'kind': 'hbars', 'label': label, 'legend': legend,
            'rows': [{'name': n, 'a': round(a / hi * 100), 'b': round(b / hi * 100), 'text': t} for n, a, b, t in rows]}


def _pic(title, context, pills, kpis, charts, note=''):
    return {'title': title, 'context': context, 'pills': pills, 'kpis': kpis, 'charts': charts, 'note': note}


# ------------------------------------------------------------------------------------------------ the analyses
ANALYSES = [
    # ======================================================================================== Executive Overview
    {
        'slug': 'executive-overview', 'icon': 'gauge', 'plan': 'starter', 'group': 'daily',
        'label': _('Executive Overview'),
        'short': _('Every key figure of a property on one page, with pickup, top breakdowns and open actions.'),
        'home_example': _('March is 6.3% ahead on RevPAR, but the last 7 days picked up 24 nights fewer than last year. One page shows both, and where the gap is.'),
        'title': 'Executive Overview: a hotel\'s key figures on one page',
        'description': 'One page per property: occupancy, ADR, RevPAR and revenue against STLY, last year, budget and '
                       'forecast, pickup, top segments, channels and accounts, and the actions still open.',
        'h1': 'The whole property, <em>on one page.</em>',
        'lead': 'Occupancy, ADR, RevPAR and revenue against same time last year, last year, budget and forecast. '
                'Pickup for yesterday, the last 7 days and the month. The top five of every breakdown, and the '
                'recommendations and activities still open. Made for the general manager and the owner\'s call.',
        'questions': [
            'Are we ahead or behind this month, and against what: last year, budget or our own forecast?',
            'What did yesterday and the last 7 days add, and at what rate?',
            'Which segment, channel, country or account is driving the change?',
            'How full are the next 30 days?',
            'What did we agree to do, and is it done?',
        ],
        'views': [
            ('Rooms', 'Occupancy, ADR, RevPAR, room revenue and total revenue as cards, each with STLY, LY, Bdgt and Fcst rows. Untick a comparison and its row goes.'),
            ('Pickup', 'Yesterday, last 7 days and month to date, in room nights, ADR and revenue, each against the same window last year.'),
            ('One container per analysis', 'Booking, groups, events, cancellations, ancillary, guests and rooms each add their key figures, if the property subscribes to that analysis. Four containers a row.'),
            ('Top-5 panels', 'Segments, channels, countries, membership levels, room types, companies, travel agents and sources. Switch each panel between mapping levels, or filter companies and agents by segment.'),
            ('Actions', 'The three highest-scored open recommendations, activities overdue or due within 14 days, and strategies in progress or late.'),
            ('Out of the page', 'Download the whole page as an Excel workbook, a sheet per breakdown. Add it to a presentation as a slide, or ask the AI Agent about it.'),
        ],
        'measures': [
            ('STLY', 'Same time last year: what was on the books for the same nights, as of the same date a year earlier. The fair comparison for a month that is not over.'),
            ('RevPAR', 'Room revenue divided by rooms available (rooms × days). It moves with both occupancy and rate.'),
            ('ADR pickup', 'ADR on the books today minus ADR on the books at the start of the window. Shows whether recent bookings came in above or below the average.'),
            ('Occupancy next 30 days', 'Room nights on the books for the next 30 nights, divided by the rooms available.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, March, business date 12 March',
            'paragraphs': [
                'The Rooms cards open green: RevPAR 180, up 6.3% on STLY, with occupancy 84.2% (+3.1 pts) and ADR 214 (+2.4%). Against budget the month is 1.8% ahead. A quick read would stop here.',
                'The Pickup table says otherwise. Yesterday was good (46 nights, 12 more than the same day last year), but the last 7 days picked up 318 nights, 24 fewer than the same week last year, at an ADR of 209, below the month\'s 214. The month is ahead because of what was booked in January, not because of what is coming in now.',
                'The Segments panel, switched to category level, shows where: wholesale nights are flat for the week, while corporate is up. The Companies panel, filtered to corporate, shows the top account 18% behind STLY.',
                'At the bottom, the top recommendation is already there: a soft-dates alert for 24–27 March. The activity "Call the top corporate account about Q2 volume" is due in 3 days.',
            ],
            'actions': [
                'Revenue manager: open a mid-week offer for 24–27 March in the direct channel.',
                'Sales: bring the call with the top corporate account forward to this week.',
                'GM: download the workbook for the owner\'s call, with the pickup table on the first sheet.',
            ],
        },
        'pic': _pic('Executive Overview', 'Analysis · March · Marina Bay Hotel', ['Marina Bay Hotel', 'This month', 'STLY · LY · Bdgt · Fcst'], [
            _kpi('Occupancy', '84.2%', '+3.1 pts'), _kpi('ADR', '214', '+2.4%'), _kpi('RevPAR', '180', '+6.3%'), _kpi('Room revenue', 'USD 1.40M', '+6.3%'),
        ], [
            _table('Pickup vs STLY', ['Window', 'Nights', 'vs STLY', 'ADR', 'Revenue', 'vs STLY'], [
                ['Yesterday', '46', '+12', '221', '10.2k', '+31%'],
                ['Last 7 days', '318', '−24', '209', '66.5k', '−6%'],
                ['Month to date', '1,142', '+96', '212', '242.1k', '+11%'],
            ]),
            _hbars('Top segments · room nights', [('Transient retail', 38, 36, '38%'), ('Corporate', 22, 19, '22%'), ('Wholesale', 17, 18, '17%'),
                                                  ('Group', 14, 16, '14%'), ('Package', 9, 11, '9%')]),
        ]),
        'who': ['General managers', 'Owners and asset managers', 'Directors of revenue', 'Cluster leaders'],
        'faqs': [
            ('Can I see several hotels on the Executive Overview?', 'It shows one property at a time, so every figure and panel belongs to one hotel. Switch the property in the picker. For several hotels side by side, use the dashboard or the On the books matrix.'),
            ('Why are some areas missing for a property?', 'Each area follows the property\'s subscriptions. If a hotel does not subscribe to, say, Events & Catering, its events figures are not shown. Rooms always shows.'),
            ('Which comparisons are there?', 'Same time last year, last year, budget and forecast. Tick the ones you want; the cards and pickup follow.'),
        ],
        'related': ['booking-pace-pickup', 'business-mix', 'groups-blocks'],
    },
    # ======================================================================================== Booking Pace & Pickup
    {
        'slug': 'booking-pace-pickup', 'icon': 'trend', 'plan': 'starter', 'group': 'daily',
        'label': _('Booking Pace & Pickup'),
        'short': _('Pickup, pace against last year, an on-the-books matrix, pricing by rate band and lead time.'),
        'home_example': _('Pickup is 7% behind last year in total, yet Friday and Saturday picked up three times more. The chart shows the two nights to price up and the four to help.'),
        'title': 'Hotel booking pace and pickup analysis',
        'description': 'Pickup by night or month, pace against same time last year, an on-the-books matrix with any two '
                       'dimensions, ADR by rate band and lead time, compared like for like.',
        'h1': 'See demand forming, <em>night by night.</em>',
        'lead': 'What was picked up since yesterday, in the last 7 days or any window you pick. How that compares with the '
                'same point last year. Where the rate sits, and how far ahead guests book. Five views on one page, all '
                'from the same numbers.',
        'questions': [
            'Which future nights moved since yesterday, and by how much?',
            'Are we ahead of last year for the next 90 days, and in which segment?',
            'What do we still need to pick up to reach the forecast?',
            'How many nights are we selling at low rates, and which segment pulls ADR down?',
            'Are guests booking later than last year?',
        ],
        'views': [
            ('Pickup', 'Room nights and revenue added in the window, by stay night (up to 92 days) or by month beyond that, against STLY pickup. ADR picked up and STLY ADR as lines. Expand any segment or channel row in place, tick rows to filter the chart.'),
            ('Pace vs LY', 'On the books against same time last year and against last year\'s actual, with your forecast: forecast vs last year, and forecast vs on the books, the part still to pick up.'),
            ('On the books matrix', 'Any two dimensions: property, hotel country, city, cluster, your own property attributes, date, week, month, day of week, segment or channel at any mapping level. Revenue or RevPAR, nights or occupancy, ADR and its gap to the line, and pickup, against STLY, LY, forecast and budget.'),
            ('Pricing', 'ADR distribution: room nights by rate band (zero rate, then up to ten bands drawn from your own rates), against STLY or LY. Each segment\'s, channel\'s and room type\'s contribution to ADR, and the rate and mix effects behind the change.'),
            ('Lead time', 'Room nights by days between booking and arrival, in bands from same day to 181+ days, against STLY, with the last-minute share card on top.'),
        ],
        'measures': [
            ('Pickup', 'On the books now minus on the books at the start of the window, for the same future nights.'),
            ('Like for like STLY', 'For a group of hotels, a hotel without pace last year is left out of the STLY comparison only, and named in a note. Totals still include it.'),
            ('ADR gap', 'In the matrix, a row\'s ADR against its parent line. Shows which segment sells above or below the hotel\'s rate.'),
            ('Rate and mix effect', 'Splits an ADR change into rates moving within each segment (rate effect) and business moving between segments (mix effect).'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, pickup for the next 14 nights, as of 12 March',
            'paragraphs': [
                'The Pickup card reads 318 nights in the last 7 days, 7% behind STLY. That number alone would send the team looking for a general problem.',
                'The chart by stay night shows there isn\'t one. Friday 20 and Saturday 21 picked up 34 and 29 nights, against 12 and 10 at the same point last year, and their ADR picked up at 238, well above the 214 on the books. Tuesday 24 to Friday 27 picked up 3 to 6 nights each, against 14 to 18 last year. Expanding the segment rows: the weekend is transient retail, the weak days are corporate and wholesale.',
                'The Pricing tab completes the picture. 11% of March nights sit in the lowest band (under 150), up 3 points on STLY, nearly all wholesale static. The contribution table shows wholesale cost the month 4 ADR points through mix alone.',
            ],
            'actions': [
                'Close the two lowest rate bands for 20–21 March; the demand is there.',
                'Ask the wholesale partners for 24–27 March at their dynamic rate, not the static contract.',
                'Check the matrix again on Monday, by day of week and segment, to see if mid-week moved.',
            ],
        },
        'pic': _pic('Booking Pace & Pickup', 'Analysis · Pickup · last 7 days', ['Marina Bay Hotel', 'Last 7 days', 'By stay night'], [
            _kpi('Pickup, 7 days', '318 nights', '−7%'), _kpi('On the books', '6,520 nights', '+5.4%'), _kpi('ADR on the books', '214', '+2.4%'),
            _kpi('Last-minute share', '11.8%', '!+1.6 pts'),
        ], [
            _bars('Pickup by stay night vs STLY', [9, 11, 14, 16, 34, 29, 7, 8, 3, 6, 5, 4, 12, 6], [10, 12, 11, 15, 12, 10, 8, 9, 14, 16, 18, 15, 13, 8],
                  [str(d) for d in range(16, 30)],
                  (4, 'Fri 20: +34 nights · STLY +12 · ADR 238')),
        ]),
        'who': ['Revenue managers', 'Directors of sales', 'Cluster revenue leaders', 'General managers'],
        'faqs': [
            ('Where does pace come from?', 'From the PMS pace history in the daily extract. For months beyond that history, pickup is rebuilt from booking dates, this year and last year alike, so the card and the chart always show the same total. The chart says which source it used.'),
            ('Is STLY the same date last year or 364 days back?', 'The same calendar date a year back. 364 days is only used to line up weekdays in forecast and budget modelling.'),
            ('Can I build my own table?', 'Yes. The On the books matrix takes any two dimensions, including your own property attributes such as brand or region, and exports to Excel.'),
        ],
        'related': ['executive-overview', 'business-mix', 'cancellations'],
    },
    # ======================================================================================== Business mix
    {
        'slug': 'business-mix', 'icon': 'layers', 'plan': 'starter', 'group': 'daily',
        'label': _('Business Mix'),
        'short': _('Room nights, ADR and revenue by segment, against last year, at any mapping level.'),
        'home_example': _('Wholesale grew 22% while its ADR fell 9%. The mix table shows what that growth cost in rate.'),
        'title': 'Hotel business mix by market segment',
        'description': 'Room nights, ADR and revenue by market segment against same time last year and last year, at '
                       'group, category or standard segment level, with the fastest-growing segments.',
        'h1': 'Who fills the hotel, <em>and at what rate.</em>',
        'lead': 'Every segment\'s room nights, ADR, revenue and share of the mix, against same time last year and last '
                'year. Read it at group, category or standard level, the same way for every property, because every '
                'property\'s codes are mapped to one standard.',
        'questions': [
            'Which segments grew, and did they grow at the right rate?',
            'Is the mix moving towards cheaper business?',
            'Which segment is new this year, and which one went quiet?',
            'Do all our hotels sell the same mix?',
        ],
        'views': [
            ('Mix table', 'Segment rows with room nights, ADR, revenue and mix, each with value, variance and % change against STLY or LY.'),
            ('Levels', 'Switch between group (for example Transient, Group, Contract), category and standard segment. Growth cards follow the level.'),
            ('Fastest-growing', 'The segments that added the most nights against last year, and the ones that lost the most.'),
            ('Filters', 'Filter by channel to see, say, only the mix sold through OTAs.'),
        ],
        'measures': [
            ('Mix', 'A segment\'s share of the hotel\'s room nights or revenue.'),
            ('Segment level', 'Group, category and standard segment come from your mapping. Each PMS market code is mapped once.'),
            ('Variance', 'This period minus the comparison, in the measure\'s own unit.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, March on the books',
            'paragraphs': [
                'Room nights are up 5.4% on STLY. The mix table, at category level, shows where. Wholesale is up 22% in nights while its ADR is down 9%, to 151. Corporate is up 8% at a steady rate. Transient retail is flat in nights but up 4% in rate.',
                'Wholesale now makes 17% of the month, against 15% last year. On its own that is fine. But the Pricing tab of Booking Pace shows the extra wholesale nights sit on Tuesdays and Wednesdays at the static contract rate, the same nights where retail sold at 205 last year.',
            ],
            'actions': [
                'Revenue manager: keep wholesale allotments for low-demand nights only, and check the static contracts\' release dates.',
                'Sales: compare corporate growth by account in Accounts & Partners before the next quarter\'s targets.',
            ],
        },
        'pic': _pic('Business Mix', 'Analysis · March · by segment category', ['Marina Bay Hotel', 'This month', 'Category level'], [
            _kpi('Room nights', '6,520', '+5.4%'), _kpi('ADR', '214', '+2.4%'), _kpi('Direct share', '31.4%', '+2.2 pts'), _kpi('Wholesale share', '17.0%', '+2.3 pts'),
        ], [
            _table('Mix vs STLY', ['Segment', 'Nights', 'vs STLY', 'ADR', 'vs STLY', 'Mix'], [
                ['Transient retail', '2,480', '+0.6%', '246', '+4.0%', '38%'],
                ['Corporate', '1,430', '+8.1%', '205', '+0.5%', '22%'],
                ['Wholesale', '1,110', '+22.0%', '151', '−9.0%', '17%'],
                ['Group', '910', '−4.2%', '188', '+3.3%', '14%'],
                ['Package', '590', '−2.5%', '262', '+1.2%', '9%'],
            ], bar=1),
        ]),
        'who': ['Revenue managers', 'Directors of sales', 'Commercial directors'],
        'faqs': [
            ('Our hotels use different market codes. Does that work?', 'Yes. Each property\'s codes are mapped once to a standard segment, so the mix compares across hotels at any level.'),
            ('Can I see mix by revenue instead of nights?', 'Yes. The table shows nights, ADR, revenue and mix side by side.'),
        ],
        'related': ['distribution', 'accounts-partners', 'booking-pace-pickup'],
    },
    # ======================================================================================== Distribution
    {
        'slug': 'distribution', 'icon': 'network', 'plan': 'starter', 'group': 'daily',
        'label': _('Distribution'),
        'short': _('Channels and booking sources: direct, OTA, GDS and wholesale, with their rates and lead times.'),
        'home_example': _('Direct share is up 2.2 points, but static wholesale grew faster. The channel table shows which contracts to look at.'),
        'title': 'Hotel distribution channel analysis',
        'description': 'Room nights, ADR and revenue by channel and booking source: direct, OTA, GDS, wholesale dynamic '
                       'and static, against last year, with lead time.',
        'h1': 'Know what each channel <em>really brings.</em>',
        'lead': 'Direct, OTA, GDS, wholesale dynamic and wholesale static, side by side: room nights, ADR, revenue and '
                'share against last year. The booking source comes from the rate code first, so a wholesale rate sold '
                'through an OTA is still counted as wholesale.',
        'questions': [
            'Is direct growing faster than the OTAs?',
            'How much of wholesale is dynamic, and how much on static contracts?',
            'Which channel books earliest, and which one fills last-minute gaps?',
            'Are we paying commission on business that would have come direct?',
        ],
        'views': [
            ('Channel table', 'Each channel with room nights, ADR, revenue and mix, against STLY or LY. Expand a channel to its sources.'),
            ('Shares', 'Direct share, OTA share, wholesale share, and the dynamic/static split of wholesale.'),
            ('Levels and filters', 'Read channels at group, category or standard level, and filter by segment.'),
        ],
        'measures': [
            ('Booking source', 'Taken from the rate code\'s source code first, then the reservation\'s source. Mapped to a standard channel per property.'),
            ('Wholesale dynamic / static', 'Dynamic wholesale rates follow your public rate; static ones are fixed in a contract.'),
            ('Lead time', 'Days between booking and arrival, on average.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, year to date',
            'paragraphs': [
                'Direct share is 31.4%, up 2.2 points on last year: the brand website alone added 410 nights at an ADR of 241. OTA share fell 1.1 points.',
                'Wholesale tells two stories. Dynamic wholesale grew 9% at an ADR of 178, close to the public rate. Static wholesale grew 31% at 139, and books 68 days ahead on average: those nights were sold before the hotel knew how strong the season would be.',
            ],
            'actions': [
                'Move one static partner to dynamic rates at the next contract review.',
                'Keep the direct-booking offer running: it is adding nights above the average rate.',
            ],
        },
        'pic': _pic('Distribution', 'Analysis · year to date · by channel', ['Marina Bay Hotel', 'Year to date', 'vs LY'], [
            _kpi('Direct share', '31.4%', '+2.2 pts', 'vs LY'), _kpi('OTA share', '27.9%', '!−1.1 pts', 'vs LY'),
            _kpi('Wholesale share', '18.6%', '+3.0 pts', 'vs LY'), _kpi('Wholesale dynamic', '58%', '−6 pts', 'vs LY'),
        ], [
            _table('Channels vs LY', ['Channel', 'Nights', 'vs LY', 'ADR', 'Lead time'], [
                ['Brand website', '5,920', '+7.4%', '241', '24 d'],
                ['OTA', '5,260', '+0.8%', '219', '17 d'],
                ['GDS', '2,310', '+5.1%', '203', '11 d'],
                ['Wholesale dynamic', '2,040', '+9.0%', '178', '41 d'],
                ['Wholesale static', '1,470', '+31.0%', '139', '68 d'],
                ['Phone & e-mail', '1,830', '−3.6%', '196', '29 d'],
            ], bar=1),
        ]),
        'who': ['Distribution managers', 'Revenue managers', 'E-commerce managers'],
        'faqs': [
            ('Why is a booking from an OTA shown as wholesale?', 'Because its rate code is a wholesale rate. The rate code\'s source wins, so commission and pricing questions land in the right channel.'),
            ('Can I compare channels across hotels?', 'Yes. Channels are mapped to one standard per property, so every hotel reads the same list.'),
        ],
        'related': ['business-mix', 'accounts-partners', 'booking-pace-pickup'],
    },
    # ======================================================================================== Accounts & Partners
    {
        'slug': 'accounts-partners', 'icon': 'briefcase', 'plan': 'essentials', 'group': 'commercial',
        'label': _('Accounts & Partners'),
        'short': _('Companies, travel agents and sources: who brings the nights, at what discount, and who is slipping.'),
        'home_example': _('12 accounts make 80% of corporate nights. One of them is 31% behind last year, and the table shows it before the quarterly review.'),
        'title': 'Hotel account production: companies, agents and sources',
        'description': 'Room nights, revenue and ADR by company, travel agent and source against last year, in 80/20 '
                       'tiers, with each account\'s discount to your retail rate and accounts gained or lost.',
        'h1': 'Your accounts, <em>ranked by what they bring.</em>',
        'lead': 'Every company, travel agent and source with its room nights, revenue and ADR against same time last '
                'year or last year. Ranked in 80/20 tiers on room nights, with the discount each account gets against '
                'your retail rate, and the accounts you gained and lost.',
        'questions': [
            'Which accounts make 80% of our nights?',
            'Which key account is producing less than last year?',
            'How deep is each account\'s discount against the retail rate, and is the volume worth it?',
            'Which accounts are new this year, and which ones stopped booking?',
        ],
        'views': [
            ('Accounts table', 'Companies, travel agents or sources with nights, revenue, ADR, discount to retail and mix, against STLY or LY.'),
            ('80/20 tiers', 'Accounts sorted into the few that make 80% of room nights and the long tail.'),
            ('Gained and lost', 'Accounts with nights this period and none in the comparison, and the other way round.'),
            ('Filters', 'Segment and channel filters, so corporate accounts and leisure partners can be read apart.'),
        ],
        'measures': [
            ('Discount to retail', 'An account\'s revenue against its nights sold at the property\'s retail ADR, minus one. Retail is the segment category you tick as best available rate.'),
            ('80/20 tier', 'Accounts ranked by room nights; the top tier adds up to 80% of the total.'),
            ('Accounts across hotels', 'For a group, accounts are merged by name across properties.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, corporate accounts, January to March',
            'paragraphs': [
                '12 of 140 corporate accounts make 80% of corporate nights. The table, filtered to the corporate segment and sorted by nights, puts an energy company first with 640 nights, up 14% on STLY, at a 16% discount to retail.',
                'Third on the list, a consulting firm is 31% behind STLY: 210 nights against 304. Its ADR held, so this is volume going elsewhere, not a rate problem. A travel agent further down gets a 27% discount for 90 nights, deeper than the energy company gets for seven times the volume.',
                'Accounts gained: 14, with 380 nights between them. Accounts lost: 9, which brought 260 nights at this point last year.',
            ],
            'actions': [
                'Sales: meet the consulting firm this month and ask where the nights went.',
                'Revenue: bring the travel agent\'s rate in line with its volume at the next contract review.',
                'Use the lost-accounts list for the sales team\'s call plan.',
            ],
        },
        'pic': _pic('Accounts & Partners', 'Analysis · Q1 · companies', ['Marina Bay Hotel', 'Corporate', 'vs STLY'], [
            _kpi('Top 10 accounts share', '64%', '+3 pts'), _kpi('Accounts gained', '14', '+5'), _kpi('Accounts lost', '9', '!+2'), _kpi('Corporate nights', '4,120', '+8.1%'),
        ], [
            _table('Companies, 80/20 on room nights', ['Account', 'Tier', 'Nights', 'vs STLY', 'ADR', 'Disc. to retail'], [
                ['Energy company', 'Top 80%', '640', '+14.0%', '197', '−16%'],
                ['Airline crew', 'Top 80%', '590', '+3.2%', '142', '−39%'],
                ['Consulting firm', 'Top 80%', '210', '−31.0%', '209', '−11%'],
                ['Bank, regional office', 'Top 80%', '205', '+6.8%', '201', '−14%'],
                ['Engineering group', 'Tail', '96', '+41.0%', '214', '−9%'],
                ['Travel agent', 'Tail', '90', '−8.0%', '171', '−27%'],
            ], bar=2),
        ]),
        'who': ['Directors of sales', 'Account managers', 'Revenue managers'],
        'faqs': [
            ('Do you show guest names?', 'No. Accounts are companies, travel agents and sources. Guests never appear.'),
            ('What is the retail rate?', 'The ADR of the segment categories you tick as "Retail (best available rate)" in the mappings, per property.'),
            ('Why 80/20 on nights and not revenue?', 'Nights show how much of the hotel an account fills; the ADR and discount columns show what it pays for it.'),
        ],
        'related': ['business-mix', 'distribution', 'guest-insights'],
    },
    # ======================================================================================== Guest insights
    {
        'slug': 'guest-insights', 'icon': 'users', 'plan': 'essentials', 'group': 'commercial',
        'label': _('Guest Insights & Source Markets'),
        'short': _('Countries, nationalities, loyalty levels, party types, lead time and returning guests. Totals only.'),
        'home_example': _('Germany is up 41% in nights and books 74 days ahead; India is growing through OTAs at 12 days. Two markets, two different plans.'),
        'title': 'Hotel guest insights and source market analysis',
        'description': 'Room nights, revenue and ADR by country, nationality, loyalty level, party type, lead time and '
                       'length of stay, with returning guests and members at risk. Totals only, no guest names.',
        'h1': 'Where your guests come from, <em>and how they book.</em>',
        'lead': 'Source markets, nationalities, loyalty levels, families and couples, lead time and length of stay, '
                'with room nights, revenue and ADR against last year. Returning guests and members at risk are counts. '
                'Nobody is ever named.',
        'questions': [
            'Which countries make 80% of our nights, and which are growing fastest?',
            'How does each market book: how early, for how long, through which channel?',
            'How many guests come back, and what are they worth over time?',
            'How many of our members have not stayed for a while?',
        ],
        'views': [
            ('Guest mix table', 'Switch between region, country, nationality, membership, party type, gender, new or returning, lead time and length of stay. Flags before every country.'),
            ('Source markets', 'One table by country, in 80/20 tiers on room nights, with each market\'s profile: transient share, top nationalities, party type, returning share, lifetime value, top room type.'),
            ('Loyalty & membership', 'Nights and revenue by membership level, member share, redemption share, and members at risk by level (counts).'),
            ('Returning guests', 'How many guests came back, and guest value by the year of their first stay.'),
            ('Booking pattern by market', 'Lead time, length of stay and channel for each source market.'),
        ],
        'measures': [
            ('Returning guest', 'A guest profile with an earlier stay at the property. Counted in guests, not nights.'),
            ('Guest lifetime value', 'Revenue of a guest profile over all its stays, averaged.'),
            ('Members at risk', 'Members who stayed before and have not stayed or booked for a set time, counted by level.'),
            ('80/20 tier', 'Countries ranked by room nights; the top tier adds up to 80%.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, source markets, winter season',
            'paragraphs': [
                'Nine countries make 80% of room nights. The United Kingdom leads with 2,940 nights, flat on last year. Germany is the fastest-growing market, up 41% to 1,610 nights, with an average lead time of 74 days and mostly through wholesale.',
                'India grew 27%, but books 12 days ahead and mostly through OTAs, with a shorter stay (2.3 nights against 4.1 for Germany). The returning-guests card shows 14% of guests came back; for the United Kingdom it is 22%.',
                'The Loyalty view counts 310 elite members at risk: they stayed last year and have nothing on the books.',
            ],
            'actions': [
                'Marketing: target India with short-lead campaigns in the OTA and direct channels, not early-booking offers.',
                'Sales: ask the German wholesale partners for next winter\'s allotment now; that market books early.',
                'Loyalty: send the at-risk count to the brand team with a win-back offer.',
            ],
        },
        'pic': _pic('Source Markets', 'Analysis · winter · by country', ['Marina Bay Hotel', 'Season', '80/20 on nights'], [
            _kpi('Feeder countries', '9 = 80%', '−1'), _kpi('Repeat guests', '14%', '+2 pts'), _kpi('Member share', '23%', '+1.4 pts'), _kpi('Guest lifetime value', 'USD 1,180', '+6%'),
        ], [
            _table('Countries vs STLY', ['Country', 'Nights', 'vs STLY', 'ADR', 'Lead time', 'Returning'], [
                ['United Kingdom', '2,940', '+0.4%', '228', '46 d', '22%'],
                ['Germany', '1,610', '+41.0%', '183', '74 d', '11%'],
                ['India', '1,240', '+27.0%', '207', '12 d', '9%'],
                ['Saudi Arabia', '1,180', '+5.5%', '246', '9 d', '18%'],
                ['United States', '960', '−6.1%', '239', '38 d', '13%'],
                ['France', '710', '+3.0%', '211', '52 d', '10%'],
            ], bar=1),
        ]),
        'who': ['Marketing and e-commerce', 'Directors of sales', 'Loyalty managers', 'Revenue managers'],
        'faqs': [
            ('Do you list guests or members?', 'No. Every figure is a total: nights, revenue, counts. Members at risk are a count by level, never a list of names.'),
            ('Where do country and nationality come from?', 'From the guest profile in your PMS, without names, e-mails or phone numbers. See the data we collect.'),
        ],
        'related': ['accounts-partners', 'rooms-inventory', 'cancellations'],
    },
    # ======================================================================================== Rooms & Inventory
    {
        'slug': 'rooms-inventory', 'icon': 'bed', 'plan': 'essentials', 'group': 'commercial',
        'label': _('Rooms & Inventory'),
        'short': _('Room types booked and stayed, free and paid upgrades, and the value of rooms out of order.'),
        'home_example': _('40% of Club nights at the weekend are free upgrades. The rooms table shows the paid upgrades the hotel is giving away.'),
        'title': 'Hotel room type, upgrade and inventory analysis',
        'description': 'Room nights, ADR and occupancy by room type, booked against stayed, free and paid upgrades by '
                       'membership and segment, and out-of-order rooms with their lost value.',
        'h1': 'Every room type, <em>booked and stayed.</em>',
        'lead': 'Which room types sell, at what rate and how full. Which guests were moved up, whether they paid for it, '
                'and what rooms out of order cost you. Combined rooms are left out of the inventory, so occupancy is '
                'never understated.',
        'questions': [
            'Which room types run full, and which ones sit empty?',
            'How many upgrades do we give away, and to whom?',
            'Are our premium rooms sold, or filled with free upgrades?',
            'What did rooms out of order cost us this month?',
        ],
        'views': [
            ('Room types', 'Room nights, ADR, revenue and occupancy by room type, mapping group or category, with out-of-order room nights next to each.'),
            ('Booked vs stayed', 'What guests booked against what they stayed in. Moves between base rooms (standard, deluxe, family) are never counted as upgrades.'),
            ('Upgrades', 'Free and paid upgrades by membership level, segment and property. An upgrade is paid when the stay carries an upgrade or upsell package from your mapping.'),
            ('Out of order', 'Room nights out of order and their lost value, by room type.'),
        ],
        'measures': [
            ('Upgrade rate', 'Share of room nights stayed in a premium category above the one booked.'),
            ('Paid upgrade', 'An upgraded night with an upgrade or upsell package on the stay.'),
            ('Out-of-order lost value', 'Out-of-order room nights valued at the room type\'s ADR.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, room types, February',
            'paragraphs': [
                'The upgrade rate is 9.4% of nights; 31% of those upgrades were paid. Club rooms were 96% full at weekends, but the booked-vs-stayed view shows 40% of those weekend Club nights were guests who booked a Deluxe room.',
                'The Membership view explains most of it: elite members get a free upgrade, and they make 62% of the free upgrades. The rest are front-desk moves on full nights.',
                'Out of order: 212 room nights, worth USD 38,600 at the room types\' ADR, half of it in Premier rooms during a refurbishment that ran a week late.',
            ],
            'actions': [
                'Front office: offer paid Club upgrades at check-in on Thursdays and Fridays before the free upgrades are given.',
                'Revenue: hold back two Club rooms for sale at the weekend instead of using them for upgrades.',
                'Engineering: put a date on the remaining Premier rooms; the lost value is on the GM\'s page every day.',
            ],
        },
        'pic': _pic('Rooms & Inventory', 'Analysis · February · room types', ['Marina Bay Hotel', 'Last month', 'vs STLY'], [
            _kpi('Occupancy', '81.7%', '+2.0 pts'), _kpi('Upgrade rate', '9.4%', '!+1.8 pts'), _kpi('Out-of-order nights', '212', '!+140'), _kpi('Out-of-order value', 'USD 38.6k', '!+29.1k'),
        ], [
            _table('Room types', ['Room type', 'Nights', 'Occupancy', 'ADR', 'Upgraded in', 'Paid'], [
                ['Deluxe King', '2,310', '84%', '196', '—', '—'],
                ['Deluxe Twin', '1,640', '79%', '192', '—', '—'],
                ['Premier', '980', '71%', '238', '18%', '35%'],
                ['Club', '620', '88%', '289', '40%', '22%'],
                ['Suite', '160', '57%', '442', '26%', '48%'],
            ], bar=1),
        ]),
        'who': ['Revenue managers', 'Front office managers', 'Rooms division managers'],
        'faqs': [
            ('How do you know a room was upgraded?', 'The PMS keeps the room type booked and the room type stayed. An upgrade is a stay in a premium category above the booked one, following the order of your room type mapping.'),
            ('Our family rooms are two connected rooms. Are they counted twice?', 'No. Mark combined room types as "Not in total inventory": their nights count, their rooms are left out of the totals.'),
        ],
        'related': ['guest-insights', 'ancillary-packages', 'business-mix'],
    },
    # ======================================================================================== Groups & Blocks
    {
        'slug': 'groups-blocks', 'icon': 'calendar', 'plan': 'professional', 'group': 'specialist',
        'label': _('Groups & Blocks'),
        'short': _('Group pace by status, block pickup, cut-offs, conversion, and displacement with a break-even rate.'),
        'home_example': _('A 120-room group at 175 looks good. Displacement shows the break-even rate is 166, so it is worth 2,940 to the hotel on those nights, or more on others.'),
        'title': 'Hotel group and block analysis with displacement',
        'description': 'Group pace by status, block pickup and changes, cut-offs and rooms left, conversion, and a '
                       'displacement view that works out a group\'s profit and its break-even rate.',
        'h1': 'Every group, <em>worth what it costs.</em>',
        'lead': 'Group room nights by status against last year, what each block picked up since yesterday, which blocks '
                'are close to cut-off with rooms still free, and how many tentatives turn definite. Before you sign, '
                'displacement tells you what the group is worth after the transient business it pushes out.',
        'questions': [
            'How much group business do we have on the books, definite and tentative, against last year?',
            'Which blocks are near their cut-off with rooms not picked up?',
            'What changed in our groups since yesterday: new, up, down, cancelled?',
            'What share of tentative business turns definite?',
            'Is this group worth taking at this rate on these dates?',
        ],
        'views': [
            ('Pace by status', 'Group room nights and revenue by status bucket (by default definite, tentative, prospect; mapped by you), by stay month, against STLY.'),
            ('Pickup & changes', 'What blocks picked up yesterday, in 7 days and month to date, from a daily copy of every block, and a change log: new, up, down, nights only, removed, with the status move.'),
            ('Group list', 'Each block with arrival, status, rooms blocked and picked up, cut-off date and rooms remaining.'),
            ('Behaviour', 'Group lead time, length of stay, pickup at cut-off and how often blocks end above their size.'),
            ('Displacement', 'Group revenue, commission and room costs, against the transient revenue it displaces and the costs saved on it: the group\'s profit, and its break-even rate.'),
            ('Group pricing', 'A suggested group rate per date from forecast demand, last year and what is on the books.'),
        ],
        'measures': [
            ('Conversion', 'Definite and tentative room nights (actual included) divided by those plus lost, cancelled and turned-down room nights.'),
            ('Unpicked block rooms', 'Rooms blocked minus rooms picked up, for blocks still open.'),
            ('Displaced revenue', 'Transient room nights the hotel would have sold on those nights, from the forecast, at their expected ADR.'),
            ('Break-even rate', 'The group rate at which the group\'s profit after displacement is zero.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, a 3-night conference request, 120 rooms, Wednesday to Saturday',
            'paragraphs': [
                'Sales asks for 120 rooms a night for 3 nights (360 room nights) at 175. That is 63,000 of room revenue. After 10% commission (6,300) and the cost of servicing the rooms (28 a night, 10,080), it looks like 46,620 for the hotel.',
                'Displacement takes the forecast into account. On those three nights the hotel expects to sell 210 of the same rooms to transient guests at an ADR of 236: 49,560 of revenue pushed out, less 5,880 of room costs saved on them. The group\'s profit after displacement is 2,940, and the break-even rate is 166.',
                'At 175 the group is barely worth it. Moved to Sunday–Tuesday, where the forecast displaces 40 nights, the same group at the same rate is worth about 38,000.',
            ],
            'actions': [
                'Sales: offer Sunday to Tuesday at 175, or the requested dates at 195 or more.',
                'Check Groups & Blocks on Monday: two tentatives on the same dates, 80 rooms between them, have cut-offs in 9 days.',
            ],
        },
        'pic': _pic('Groups & Blocks', 'Analysis · displacement · 3 nights', ['Marina Bay Hotel', 'Next 90 days', 'Definite · Tentative'], [
            _kpi('Unpicked block rooms', '410', '!+65'), _kpi('Block pickup', '72%', '+4 pts'), _kpi('Blocks near cut-off', '4', '!+1'), _kpi('Conversion', '63%', '−5 pts'),
        ], [
            _table('Displacement for the request', ['Line', 'Amount'], [
                ['Group revenue (gross)', '63,000'],
                ['Commission', '−6,300'],
                ['Group room costs', '−10,080'],
                ['Displaced revenue', '−49,560'],
                ['Costs saved on displaced', '+5,880'],
                ['Profit', '+2,940'],
            ], note='Break-even rate 166 · requested 175'),
            _table('Blocks near cut-off', ['Block', 'Status', 'Picked up', 'Cut-off', 'Left'], [
                ['Medical congress', 'Definite', '148 / 180', '9 days', '32'],
                ['Incentive group', 'Tentative', '0 / 60', '9 days', '60'],
                ['Sports team', 'Definite', '38 / 40', '3 days', '2'],
                ['Corporate offsite', 'Tentative', '12 / 20', '14 days', '8'],
            ]),
        ]),
        'who': ['Directors of sales', 'Group and MICE sales', 'Revenue managers', 'General managers'],
        'faqs': [
            ('Where does group pickup come from?', 'From a daily copy of every block (status, nights and revenue by stay month), taken after each load. Pickup and STLY are exact from the first day the copy runs.'),
            ('Can we change what counts as definite or tentative?', 'Yes. Status buckets are mapped by you, per organisation.'),
            ('What costs does displacement use?', 'The cost per occupied room, commission and the forecast transient ADR. You set the costs; the forecast comes from the platform.'),
        ],
        'related': ['events-catering', 'booking-pace-pickup', 'executive-overview'],
    },
    # ======================================================================================== Events & Catering
    {
        'slug': 'events-catering', 'icon': 'glass', 'plan': 'professional', 'group': 'specialist',
        'label': _('Events & Catering'),
        'short': _('Event pace and pickup, function space use, revenue per attendee, tentatives to chase and budget.'),
        'home_example': _('Six tentative events worth 58,000 start within 14 days and are still not definite. The Needs attention tab lists them before the space is lost.'),
        'title': 'Hotel events, catering and function space analysis',
        'description': 'Catering revenue and attendees on the books against last year, pickup, function space '
                       'occupancy, revenue per attendee, win rate, tentatives near their date, and budget by month.',
        'h1': 'Events and function space, <em>read like rooms.</em>',
        'lead': 'Catering revenue and attendees on the books against same time last year, what was picked up this '
                'week, how well each function space is used, what an attendee is worth, and which tentatives need a '
                'decision now. Budget and forecast by month sit beside it.',
        'questions': [
            'How much catering business is on the books for the next 90 days, against last year?',
            'Which spaces are full, and which ones are empty on which day parts?',
            'What is an attendee worth, in banquet F&B and room hire?',
            'Which tentative events start soon and are still not confirmed?',
            'Are we on track for this month\'s catering budget?',
        ],
        'views': [
            ('Overview', 'Catering revenue, banquet F&B, room hire, attendees and events on the books, with pickup for 7 days, against STLY.'),
            ('Pace & Pickup', 'Revenue and attendees by event month against the same point last year, from a daily copy of every event.'),
            ('Event list', 'Events with date, time, space, setup, event type, segment, status, expected and guaranteed attendees, and revenue.'),
            ('Function space', 'Space occupancy and time used by space, day of week and day part. Revenue per area once space sizes are entered.'),
            ('Value & groups', 'Revenue per attendee, F&B per cover and seat fill by event type and segment.'),
            ('Needs attention', 'Tentatives within 14 days, events without a space, events still in another currency, and lost business with its reasons.'),
            ('Budget & forecast', 'Catering budget and forecast per month, typed in the platform, against what is on the books.'),
        ],
        'measures': [
            ('Revenue per attendee', 'Catering revenue divided by attendees, using the best figure available per line: billed, actual, guaranteed, expected, then forecast.'),
            ('Seat fill', 'Attendees divided by the capacity of the space for the setup.'),
            ('Function space occupancy', 'Hours booked divided by open hours, per space; combination spaces are left out of the inventory.'),
            ('Win rate', 'Definite event revenue divided by definite plus lost.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, catering, next 90 days, as of 12 March',
            'paragraphs': [
                'Catering revenue on the books for the next 90 days is 412,000, up 9% on STLY, with 7,950 attendees. Revenue per attendee is 52, against 49 last year: more room hire, same F&B.',
                'Function space: the ballroom is 71% used in the evenings but 22% in the mornings, and its two halves are almost never sold separately on weekdays. The boardrooms are full Tuesday to Thursday.',
                'Needs attention lists six tentative events starting within 14 days, worth 58,000 together. Two of them hold the ballroom on the same Thursday as a definite enquiry for 300 people.',
                'Budget & forecast: March catering budget is 160,000; on the books 131,000 with 19 days to go.',
            ],
            'actions': [
                'Catering sales: get a decision on the six tentatives this week, or release the space.',
                'Offer the ballroom\'s halves for weekday morning meetings at a day-delegate rate.',
                'Move the 300-person enquiry forward: it is worth more than the two tentatives holding its date.',
            ],
        },
        'pic': _pic('Events & Catering', 'Analysis · next 90 days · overview', ['Marina Bay Hotel', 'Next 90 days', 'Definite · Tentative'], [
            _kpi('Catering revenue, 90 days', 'USD 412k', '+9%'), _kpi('Revenue per attendee', '52', '+6%'), _kpi('Space next 30 days', '46%', '+4 pts'), _kpi('Tentatives in 14 days', '6', '!+3'),
        ], [
            _table('Function space', ['Space', 'Events', 'Attendees', 'Revenue', 'Seat fill', 'Time used'], [
                ['Ballroom', '18', '3,960', '176.4k', '82%', '71%'],
                ['Ballroom A', '6', '640', '41.2k', '74%', '19%'],
                ['Majlis', '22', '1,310', '88.5k', '69%', '54%'],
                ['Boardroom 1', '41', '520', '33.8k', '88%', '83%'],
                ['Terrace', '9', '1,520', '72.1k', '77%', '31%'],
            ], bar=3),
        ]),
        'who': ['Directors of events and catering', 'Catering sales', 'Directors of sales', 'Revenue managers'],
        'faqs': [
            ('Our events are booked in several currencies. Is that a problem?', 'No. The platform converts them on your chosen exchange rate table and lists any event it could not convert.'),
            ('Do we need to enter function space sizes?', 'Only for revenue per area. Occupancy, time used, seat fill and everything else work from the PMS data.'),
            ('Where do the event budget and forecast come from?', 'They are typed in the platform per property and month by an Owner, Admin or Manager.'),
        ],
        'related': ['groups-blocks', 'ancillary-packages', 'executive-overview'],
    },
    # ======================================================================================== Cancellations
    {
        'slug': 'cancellations', 'icon': 'ban', 'plan': 'professional', 'group': 'specialist',
        'label': _('Cancellations & No-Shows'),
        'short': _('Who cancels, how close to arrival, what it costs, and a forecast of how much of the books will cancel.'),
        'home_example': _('Of 6,520 nights on the books for March, the cancellation forecast expects 790 to cancel. That is the number to sell against, not 6,520.'),
        'title': 'Hotel cancellation and no-show analysis with forecast',
        'description': 'Cancellation and no-show rates by country, segment, channel, guarantee and account, days before '
                       'arrival, charges collected, and a machine-learning forecast of cancellations still to come.',
        'h1': 'Know what will cancel, <em>before it does.</em>',
        'lead': 'Cancellation and no-show rates against last year, how close to arrival guests cancel, who cancels '
                'most, what you charged and what you lost. A forecast, trained daily on your own history, says how '
                'much of what is on the books will not arrive.',
        'questions': [
            'Are we seeing more cancellations than last year, and from whom?',
            'How close to arrival do guests cancel?',
            'Which guarantee types and channels cancel most?',
            'How much did we lose, and how much did we charge?',
            'How many of the nights on the books will actually arrive?',
        ],
        'views': [
            ('Overview', 'Cancellation rate, no-show rate, lost revenue and days before arrival, yesterday, last 7 days and month to date, against STLY and LY.'),
            ('Days before arrival', 'Cancelled room nights by how far ahead they cancelled, this year against STLY.'),
            ('Who cancels', 'By country, nationality, segment, channel, guarantee type and account. Countries and nationalities in 80/20 tiers on room nights cancelled.'),
            ('Charges', 'Cancellation and no-show charges posted against revenue lost.'),
            ('Booked vs cancelled', 'Bookings made and bookings cancelled side by side, by booking date.'),
            ('Trend', 'The rate over time, by day up to 92 days and by month beyond.'),
            ('Forecast', 'Room nights on the books expected to cancel, per stay night, from a model trained once a day, with its measured accuracy and learning history.'),
            ('Alerts', 'Act now, Watch and Good to know: for example a market whose rate jumped, or a guarantee type that stopped holding.'),
        ],
        'measures': [
            ('Cancellation rate', 'Room nights cancelled divided by room nights booked for the same stay dates.'),
            ('Guarantee', 'Taken before check-in, because the PMS overwrites it at arrival. Guarantee types and cancellation reasons are mapped once.'),
            ('Forecast accuracy', 'Measured on the last 90 days the model has not seen. Where the model does not beat the classic rate by days out, the classic rate is used.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, March, as of 12 March',
            'paragraphs': [
                'The cancellation rate for March stays is 18.4%, up 2.9 points on STLY; no-shows are 1.7%. The days-before-arrival view shows the change sits in the last week: cancellations 4 to 7 days out are 26% of cancelled nights, against 17% last year.',
                'Who cancels, by guarantee: non-guaranteed bookings from OTAs cancel at 34%; prepaid ones at 6%. By country, one feeder market\'s rate doubled after a flight schedule change.',
                'The forecast tab expects 790 of the 6,520 nights on the books for March to cancel before arrival, 212 of them on the three peak nights of the 19th to the 21st.',
            ],
            'actions': [
                'Revenue: sell against the net figure on the peak nights, and decide how far to oversell with the forecast in hand.',
                'Distribution: move the OTA rate on peak nights to a guaranteed, non-refundable offer.',
                'Front office: check the no-show charges; 41% of no-show value was not charged.',
            ],
        },
        'pic': _pic('Cancellations & No-Shows', 'Analysis · March · days before arrival', ['Marina Bay Hotel', 'This month', 'vs STLY'], [
            _kpi('Cancellation rate', '18.4%', '!+2.9 pts'), _kpi('No-show rate', '1.7%', '!−0.2 pts'), _kpi('Lost revenue', 'USD 214k', '!+38k'), _kpi('Cancelled, days ahead', '11 d', '−4 d'),
        ], [
            _hbars('Cancelled nights by days before arrival', [('Same day', 7, 6, '7%'), ('1–3 days', 15, 14, '15%'), ('4–7 days', 26, 17, '26%'),
                                                                 ('8–14 days', 18, 19, '18%'), ('15–30 days', 19, 23, '19%'), ('31+ days', 15, 21, '15%')]),
            _table('Forecast: still to cancel', ['Stay dates', 'On the books', 'Expected to cancel', 'Net'], [
                ['1–18 March', '3,980', '398', '3,582'],
                ['19–21 March (peak)', '740', '212', '528'],
                ['22–31 March', '1,800', '180', '1,620'],
            ]),
        ]),
        'who': ['Revenue managers', 'Reservations managers', 'Distribution managers', 'Front office managers'],
        'faqs': [
            ('How is the cancellation forecast built?', 'A machine-learning model per property, trained once a day on snapshots of bookings at each number of days before arrival. Country and nationality are left out because the PMS fills them mostly at check-in.'),
            ('Is the forecast always used?', 'Only where it beats the classic cancellation rate by days out on the last 90 unseen days. Otherwise the classic rate is used, and the page says so.'),
            ('Does it show which guests cancelled?', 'No. Every view is a total by country, segment, channel, guarantee or account.'),
        ],
        'related': ['booking-pace-pickup', 'distribution', 'guest-insights'],
    },
    # ======================================================================================== Ancillary & Packages
    {
        'slug': 'ancillary-packages', 'icon': 'utensils', 'plan': 'professional', 'group': 'specialist',
        'label': _('Ancillary & Packages'),
        'short': _('F&B and other revenue per guest, in packages and on top, meal plans, outlets and who spends.'),
        'home_example': _('Wholesale guests spend 6 a night on top of their package; corporate guests spend 21. The ancillary view shows where an F&B offer pays.'),
        'title': 'Hotel ancillary revenue and package analysis',
        'description': 'F&B and other revenue per guest night and per room, split into in packages, on top of '
                       'packages and outlets, by segment, channel, country and meal plan, against last year.',
        'h1': 'What guests spend <em>beyond the room.</em>',
        'lead': 'F&B and other revenue per guest night and per occupied room, against last year. Split into what is '
                'in the package, what guests spend on top, and what outlets sell to people who are not staying. By '
                'segment, channel, country and meal plan.',
        'questions': [
            'How much do in-house guests spend beyond the room, per night?',
            'How much F&B comes with the package, and how much is spent on top?',
            'Which segments and markets spend most, and which spend nothing?',
            'Which meal plans sell, and are they priced right?',
        ],
        'views': [
            ('Overview', 'Non-room revenue, F&B, other revenue, non-room share and TRevPAR, against STLY and LY.'),
            ('Guests', 'Spend per guest night and per room: in packages, on top of packages, and outside the stay.'),
            ('Packages', 'Revenue on package rates and each package\'s F&B, from your package mapping.'),
            ('Meal plans', 'Room only, bed and breakfast, half board, full board, all inclusive: nights, ADR and spend on top.'),
            ('Who spends', 'Spend on top per guest night by segment, channel and country.'),
            ('Trend, forecast and alerts', 'The trend by day or month, an F&B forecast, and written alerts.'),
        ],
        'measures': [
            ('On top of packages', 'Guest F&B (in the stay and outside it) minus the F&B included in packages.'),
            ('Outlets & masters', 'F&B posted to outlet and master accounts, not to a guest\'s room: walk-ins and non-residents.'),
            ('F&B capture ratio', 'Share of in-house guests with F&B on their stay.'),
            ('TRevPAR', 'Total revenue (rooms, F&B and other, outlets and masters included) per available room.'),
        ],
        'example': {
            'title': 'Marina Bay Hotel, January to March',
            'paragraphs': [
                'Non-room revenue is 512,000, up 7% on STLY, but F&B per guest night fell 4% to 48. The split shows why: F&B in packages is flat, outlets and masters grew 15%, and F&B on top of packages per guest night fell from 19 to 16.',
                'Who spends, by segment: corporate guests spend 21 a night on top, transient retail 18, package guests 31 (mostly drinks), wholesale guests 6. Wholesale grew 22% this year, which pulls the average down.',
                'Meal plans: half board is 11% of nights; its guests spend 14 on top, almost all at the bar.',
            ],
            'actions': [
                'F&B: offer wholesale guests a dinner add-on at check-in, priced below the half-board difference.',
                'Revenue: review the half-board supplement; it is priced 9 below the average dinner spend.',
                'Report the outlet growth separately in the owner pack; it is non-resident business.',
            ],
        },
        'pic': _pic('Ancillary & Packages', 'Analysis · Q1 · who spends', ['Marina Bay Hotel', 'Year to date', 'vs STLY'], [
            _kpi('Non-room revenue', 'USD 512k', '+7%'), _kpi('F&B per guest night', '48', '−4%'), _kpi('F&B capture ratio', '38%', '−2 pts'), _kpi('TRevPAR', '262', '+5.8%'),
        ], [
            _table('F&B per guest night', ['Split', 'Revenue', 'Per guest night', 'vs STLY'], [
                ['In packages', '168.0k', '14', '+0.4%'],
                ['On top of packages', '196.5k', '16', '−15.8%'],
                ['Outlets & masters', '147.5k', '—', '+15.0%'],
            ]),
            _hbars('On top of packages, per guest night', [('Package', 31, 30, '31'), ('Corporate', 21, 22, '21'), ('Transient retail', 18, 19, '18'),
                                                           ('Group', 12, 14, '12'), ('Wholesale', 6, 7, '6')], unit=''),
        ]),
        'who': ['Directors of F&B', 'Revenue managers', 'General managers', 'Finance'],
        'faqs': [
            ('Why split F&B three ways?', 'Because 40 to 60% of a hotel\'s F&B is often posted to outlet and master accounts, not to guests. Mixing them would double the spend per guest.'),
            ('Is it net of tax?', 'Yes, every revenue figure is net of tax.'),
            ('Do you need the restaurant POS?', 'No. It works from the revenue posted in the PMS. A POS feed adds outlet detail when connected.'),
        ],
        'related': ['rooms-inventory', 'events-catering', 'guest-insights'],
    },
]

# Sections of the overview page, in order.
GROUPS = [
    ('daily', _('Every day'), _('The figures a revenue meeting starts with: performance, pickup, pace, mix and channels.')),
    ('commercial', _('Commercial depth'), _('Who books, who pays what, and what each room type earns.')),
    ('specialist', _('Specialist analysis'), _('Groups, events, cancellations and spend beyond the room, each on its own page.')),
]


LOCALIZED_KEYS = ['title', 'description', 'h1', 'lead', 'questions', 'views', 'measures', 'example', 'who', 'faqs']


def localized(a):
    """The analysis in the visitor's language: Arabic text from analyses_ar.AR over the English (pictures stay English)."""
    from django.utils import translation
    from .analyses_ar import AR
    if (translation.get_language() or 'en').split('-')[0] != 'ar' or a['slug'] not in AR:
        return a
    return {**a, **{k: v for k, v in AR[a['slug']].items() if k in LOCALIZED_KEYS}}


def find(slug):
    for a in ANALYSES:
        if a['slug'] == slug:
            return a
    return None


def by_group():
    return [{'key': k, 'label': label, 'text': text, 'items': [a for a in ANALYSES if a['group'] == k]} for k, label, text in GROUPS]


def plans_for(a):
    """The plans that include an analysis: its own plan and every one after it."""
    return [PLAN_NAMES[p] for p in PLAN_ORDER[PLAN_ORDER.index(a['plan']):]]


def problems():
    """What is wrong in ANALYSES (tested): unknown related slugs, plans or groups, missing pictures, Arabic text missing
    or not shaped like the English."""
    from .analyses_ar import AR
    slugs = {a['slug'] for a in ANALYSES}
    out = [f"analyses_ar: unknown slug '{k}'" for k in AR if k not in slugs]
    for a in ANALYSES:
        out += [f"{a['slug']}: related '{r}' unknown" for r in a['related'] if r not in slugs]
        if a['plan'] not in PLAN_ORDER:
            out.append(f"{a['slug']}: plan '{a['plan']}' unknown")
        if a['group'] not in {g[0] for g in GROUPS}:
            out.append(f"{a['slug']}: group '{a['group']}' unknown")
        if not a['pic']['charts']:
            out.append(f"{a['slug']}: no chart")
        ar = AR.get(a['slug'], {})
        for k in LOCALIZED_KEYS:
            if k not in ar:
                out.append(f"{a['slug']}: Arabic '{k}' missing")
            elif isinstance(a[k], list) and len(ar[k]) != len(a[k]):
                out.append(f"{a['slug']}: Arabic '{k}' has {len(ar[k])} items, English {len(a[k])}")
        if 'example' in ar and any(len(ar['example'][x]) != len(a['example'][x]) for x in ('paragraphs', 'actions')):
            out.append(f"{a['slug']}: Arabic example not shaped like the English")
    return out
