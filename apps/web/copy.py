"""Page copy: short, direct, one idea per block. Every line is translated (locale/*/LC_MESSAGES/django.po).
Facts must match what the platform does; claims the owner asked for (one-day connection, money-back guarantee,
machine-learning forecast, restaurants) are kept exactly as agreed.

FEATURES   one page each under /platform/<slug>/
SOLUTIONS  one page each under /solutions/<slug>/
INTEGRATIONS, DATASETS, NOT_COLLECTED, DIMENSIONS, MEASURES   /integrations/ and /data-we-collect/
PRICING_POINTS, PROMISES   /pricing/ and /about/
"""
from django.utils.translation import gettext_lazy as _

FEATURES = [
    {'slug': 'dashboard', 'icon': 'gauge', 'visual': 'dashboard',
     'label': _('Performance dashboard'), 'short': _('Revenue, RevPAR, occupancy and ADR against budget and last year.'),
     'title': _('Hotel performance dashboard'),
     'h1': _('Your numbers, <em>ready every day.</em>'),
     'lead': _('Revenue, RevPAR, occupancy and ADR for every property, against budget, forecast and last year. Ready before the first meeting.'),
     'description': _('A hotel performance dashboard: revenue, RevPAR, occupancy and ADR for one hotel or a portfolio, against budget, forecast and last year, updated daily.'),
     'blocks': [(_('Any period'), _('This month, month to date, year to date, last year, the last 12 months or your own dates.')),
                (_('Like for like'), _('Only properties with data for the whole period count, so one late property cannot skew a comparison.')),
                (_('One property or all'), _('Switch between a property, a cluster, a portfolio or the whole group.')),
                (_('Data you can trust'), _('If a property\'s data is late, the dashboard tells you.'))]},
    {'slug': 'insights', 'icon': 'search', 'visual': 'insights',
     'label': _('Insights & alerts'), 'short': _('Alerts and recommendations from your own data, every day.'),
     'title': _('Hotel revenue alerts and recommendations, every day'),
     'h1': _('Know what to act on, <em>every day.</em>'),
     'lead': _('After each daily load, ROInsight checks your data against the questions a revenue manager asks: which nights can take a higher rate, where you are behind last year, whether you will make budget. Each answer is an alert or a recommendation, with the figures behind it.'),
     'description': _('Hotel revenue alerts and recommendations: every day ROInsight checks pace, pickup, cancellations, segments and budget, and tells you what to act on and why.'),
     'blocks': [(_('Alerts'), _('Risks that need attention: soft dates, a jump in cancellations, a budget gap, data that arrived late.')),
                (_('Recommendations'), _('Opportunities to act on, such as raising rates on nights that are filling fast.')),
                (_('Patterns'), _('What the figures show over time: booking window, length of stay, your weakest night of the week.')),
                (_('What matters today'), _('Findings ranked by size and urgency, with the top three first. Mark each one done or dismiss it.'))]},
    {'slug': 'bi-reporting', 'icon': 'chart', 'visual': 'stay',
     'label': _('BI reporting'), 'short': _('143 business intelligence reports in 27 areas.'),
     'title': _('Business intelligence reporting for hospitality'),
     'h1': _('Your reports, <em>ready when you are.</em>'),
     'lead': _('143 business intelligence reports in 27 areas, on clean data, filtered to the properties each person may see.'),
     'description': _('Business intelligence reporting for hotels and restaurants: 143 ready reports on pace, pickup, mix, forecast, owners and more, filtered by property and role.'),
     'blocks': [(_('Grouped by subject'), _('A property subscribes to report groups. Its users see those reports, nothing else.')),
                (_('Filtered by access'), _('Everyone sees their own properties and no others.')),
                (_('Same numbers everywhere'), _('Reports and dashboard read the same data and the same codes.')),
                (_('Built for you'), _('Need a report we don\'t have? We build report groups for your team.'))]},
    {'slug': 'ai-forecasting', 'icon': 'sparkle', 'visual': 'forecast',
     'label': _('AI forecasting'), 'short': _('Machine-learning forecast for every night, rebuilt daily.'),
     'title': _('AI and machine learning forecasting for hotels'),
     'h1': _('A forecast that <em>learns every night.</em>'),
     'lead': _('Machine-learning models read your booking history, pace and events, then forecast every night of the year ahead. Your team adds its own view on top.'),
     'description': _('AI and machine learning hotel forecasting: every night of the year ahead, retrained daily on your booking history and pace, with your own versions on top.'),
     'blocks': [(_('Retrained every day'), _('The models learn from the latest bookings, cancellations and pace every night.')),
                (_('Tested on your history'), _('Each forecast is checked against past months, so you see how accurate it is.')),
                (_('Your call on top'), _('Keep your own forecast versions. The one in force feeds the dashboard.')),
                (_('Budget alongside'), _('Import the budget from Excel and track it night by night.'))]},
    {'slug': 'code-mappings', 'icon': 'layers', 'visual': 'mappings',
     'label': _('Code mappings'), 'short': _('Every property\'s codes mapped to one standard.'),
     'title': _('Standard code mappings for hotel portfolios'),
     'h1': _('One set of codes <em>for every property.</em>'),
     'lead': _('Market, source, rate and package codes differ from property to property. Map them once to one standard, based on USALI, and compare cleanly.'),
     'description': _('Map market, source, rate and package codes from every property to one USALI-based standard, so a hotel portfolio compares like for like.'),
     'blocks': [(_('New codes flagged'), _('A new code in your PMS shows up straight away, waiting to be mapped.')),
                (_('Map in bulk'), _('Map many codes at once, or copy mappings from one property to another.')),
                (_('Excel in and out'), _('Export to Excel, edit, import back.')),
                (_('One standard'), _('Short standard codes, based on USALI, the same for every property.'))]},
    {'slug': 'data-health', 'icon': 'pulse', 'visual': 'data',
     'label': _('Data health'), 'short': _('Every daily file checked, every gap flagged.'),
     'title': _('Hotel data quality and daily load monitoring'),
     'h1': _('Know the data is complete <em>before you trust it.</em>'),
     'lead': _('Every property\'s daily file is tracked: received, loaded, late or missing. Gaps are flagged before anyone reads a wrong number.'),
     'description': _('Daily data health for every property: each file tracked as received, loaded, late or missing, with gaps flagged and reloads in one click.'),
     'blocks': [(_('Status per day'), _('See every property and business date at a glance.')),
                (_('Latest date shown'), _('The dashboard shows the latest business date loaded for each property.')),
                (_('No double counting'), _('A file loaded twice never counts twice.')),
                (_('Reload in one click'), _('Ask for a missing day again without calling anyone.'))]},
    {'slug': 'users-access', 'icon': 'shield', 'visual': 'access',
     'label': _('Users & access'), 'short': _('Roles per property, clusters and portfolios.'),
     'title': _('User roles and property-level access'),
     'h1': _('Access that follows <em>your organisation.</em>'),
     'lead': _('Organisations, clusters and portfolios mirror how you run your business. Roles decide who can view and who can change.'),
     'description': _('Property-level access for hospitality teams: organisations, clusters and portfolios, five roles, and a usage report of who opened what.'),
     'blocks': [(_('Five roles'), _('Owner, Admin, Manager, Operator and Viewer.')),
                (_('Portfolios'), _('Group properties for reporting without granting extra access.')),
                (_('Usage report'), _('Page views, sign-ins and reports opened, per person.')),
                (_('Every view filtered'), _('Each person sees only the properties they are given.'))]},
]

FEATURES += [
    {'slug': 'presentations', 'icon': 'megaphone', 'visual': 'presentations',
     'label': _('Presentations'), 'short': _('Build the meeting deck from your figures. Present it or download PowerPoint.'),
     'title': _('Hotel meeting presentations with PowerPoint export'),
     'h1': _('The meeting deck, <em>built from your figures.</em>'),
     'lead': _('Pick the slides you need: dashboard figures, open recommendations, key figures from any report group. Choose the period and the currency, then present in the browser or download a PowerPoint.'),
     'description': _('Build hotel meeting decks from your own figures: dashboard cards, recommendations and report key figures. Present full screen or download PowerPoint.'),
     'blocks': [(_('Drag in the slides'), _('Pick slides from a library and put them in your order. Your deck is saved for the next meeting.')),
                (_('Any period, any currency'), _('Month by month, month to date, year to date, the full year or the last 12 months, in the currency you choose.')),
                (_('Present in the browser'), _('Full-screen 16:9 slides that you move through with the arrow keys.')),
                (_('PowerPoint you can edit'), _('The same deck as a PowerPoint file, with native charts your team can change.'))]},
    {'slug': 'meetings', 'icon': 'clipboard', 'visual': 'meetings',
     'label': _('Meetings & activities'), 'short': _('Minutes per property, and every action item followed to done.'),
     'title': _('Meeting minutes and action tracking for hotel teams'),
     'h1': _('From the meeting <em>to done.</em>'),
     'lead': _('Write the commercial meeting minutes in ROInsight. Tick the action items that matter and they move to one activities list, each with a person responsible and a deadline. Reminders go out on their own.'),
     'description': _('Minutes for hotel commercial meetings: discussion points tagged by segment, channel or account, action items with owners, deadlines and daily reminders.'),
     'blocks': [(_('Minutes with a shape'), _('Summary, attendance, discussion points, action items, decisions and a closing note for every meeting.')),
                (_('Tagged to your codes'), _('Tag a discussion point with a segment, channel, account, room type or loyalty level from your standard codes.')),
                (_('Reminders on their own'), _('The person responsible hears when an item becomes theirs, the day before it is due, and once if it runs late.')),
                (_('Who delivers'), _('A calendar of deadlines and a leaderboard per person: done on time, done late, open and overdue.'))]},
    {'slug': 'strategy', 'icon': 'trend', 'visual': 'strategy',
     'label': _('Strategies'), 'short': _('Each property\'s commercial plan, with an owner and progress.'),
     'title': _('Hotel commercial strategy tracking by property'),
     'h1': _('The plan, <em>where the team can see it.</em>'),
     'lead': _('Write down what each property will do and why, who owns it, the target and the dates. Update status and progress as the plan moves, next to the minutes and actions it came from.'),
     'description': _('Track each hotel\'s commercial strategies: what you will do and why, the owner, target, dates, status and progress, next to meeting minutes and actions.'),
     'blocks': [(_('One card per strategy'), _('What you will do and why, with a target in your own words.')),
                (_('An owner for each'), _('A colleague who can open the property, or a typed name for someone outside the platform.')),
                (_('Status and progress'), _('Not started, in progress, on hold or done, with progress from 0 to 100%.')),
                (_('Tagged like the minutes'), _('The same segment, channel and account tags as the meeting minutes, so plans and actions line up.'))]},
]

# /ai/: the AI Agent (django/bi apps/insights; the site does not name the model). Facts to keep in step with the portal: it reads data only through
# five portal tools (performance, breakdown, on the books, recommendations, chart), never SQL; access is checked by the
# portal on every call; only totals leave the server; daily question limit per user; answers arrive whole (no streaming);
# data is loaded daily, not live. Recommendations are fixed rules, not AI.
AI = {
    'examples': [
        ('pace', _('Pace'), _('How are the next 3 months pacing against same time last year?')),
        ('segments', _('Segments'), _('Which segments drove revenue this year to date?')),
        ('focus', _('This week'), _('What should I focus on this week?')),
        ('forecast', _('Forecast'), _('Forecast the next three months for me.')),
        ('month', _('This month'), _('Will we achieve the forecast this month?')),
    ],
    'answer': [
        ('sparkle', _('The answer first'), _('A few sentences that say what happened, with the numbers in them.')),
        ('grid', _('Tables when they help'), _('Months, segments or properties side by side, against last year, budget or forecast.')),
        ('chart', _('A chart from the same figures'), _('The AI Agent can draw a bar or line chart under the answer. It uses only figures it has already read.')),
        ('eye', _('How this was calculated'), _('Each answer lists the data it read: which tool, which properties, which dates, and what came back.')),
        ('pulse', _('The next question'), _('The conversation keeps its context, so "and for February?" works.')),
        ('globe', _('English or Arabic'), _('Ask in Arabic and the answer comes back in Arabic.')),
    ],
    'steps': [
        (_('You ask'), _('In your own words, about one hotel, a cluster or every property you can open.')),
        (_('The AI Agent chooses the data'), _('It picks from five portal tools: performance, breakdowns, on the books, recommendations and charts. It cannot write database queries of its own.')),
        (_('The portal checks your access'), _('Each tool refuses a property outside your access before any query runs. A query stops after 20 seconds and returns at most 400 rows.')),
        (_('Only totals go to the model'), _('Room nights, revenue, rates and percentages, and none of it is used to train the AI. Guest names and reservation details stay on our servers.')),
        (_('The answer comes back with its working'), _('Usually within a minute: the answer, a table or chart when it helps, and the list of data it read.')),
    ],
    'why': [
        ('database', _('Same numbers as your dashboard'), _('The tools read the checked summaries behind your dashboard and reports, so an answer agrees with the report you open next.')),
        ('lock', _('Access checked on every call'), _('The portal checks your properties each time the AI Agent asks for data. Your conversations are visible to you only.')),
        ('bed', _('Hotel logic built in'), _('Same time last year is the same weekday 364 days earlier, as it stood then. Pickup, budget and the system forecast are part of the tools.')),
        ('sliders', _('Costs you can predict'), _('Each user has a daily question limit, and the cost of every answer is recorded.')),
    ],
    'auto': [
        ('search', _('13 checks after every load'), _('As soon as a property\'s new data is in, ROInsight checks pace, pickup, cancellations, segments, budget and more.')),
        ('sparkle', _('A forecast retrained daily'), _('The machine-learning forecast learns from the latest bookings every day.')),
        ('megaphone', _('A notification for what matters'), _('A new high-priority finding sends one notification to the property\'s users.')),
        ('clock', _('Reminders for actions'), _('Action items from your meetings remind their owner before the deadline, and once when late.')),
    ],
    'next': [
        (_('Answers as they are written'), _('The answer will appear line by line, so you can start reading straight away.')),
        (_('A daily summary for each property'), _('A short written summary of each property\'s figures, ready when you open the platform.')),
        (_('Comments and files on actions'), _('Discuss an action item and attach the file behind it. The right people are notified.')),
    ],
    'roles': [
        (_('Revenue manager'), _('Which segments are behind for March, and by how much?'), _('The pace check that used to take an export and a pivot table.')),
        (_('General manager'), _('How did we do last month against budget?'), _('One answer before the owners\' call, with the table to share.')),
        (_('Cluster or group director'), _('Compare occupancy, ADR and RevPAR of my hotels this month.'), _('Every hotel on the same rules, side by side.')),
        (_('Owner or asset manager'), _('Is RevPAR ahead of last year, year to date?'), _('A straight answer for the properties you own, and only those.')),
    ],
}

# The questions the portal's recommendation rules answer after each daily load (django/bi apps/recommendations/engine.py,
# one per rule). Keep this list in step with the rules: the site must not promise a check the portal does not run.
INSIGHT_QUESTIONS = [
    ('Pricing', _('Which nights can take a higher rate?')),
    ('Demand', _('Which dates are falling behind last year?')),
    ('Pickup', _('Is pickup speeding up or slowing down this week?')),
    ('Cancellations', _('Are cancellations rising?')),
    ('Segments', _('Which segments are growing, and which are shrinking?')),
    ('Rate', _('Are we buying occupancy with rate, or the other way round?')),
    ('Booking window', _('Are guests booking later than a year ago?')),
    ('Length of stay', _('Are stays getting shorter?')),
    ('Weekdays', _('Which night of the week is the weakest?')),
    ('Accounts', _('Does one account hold too much of our business?')),
    ('Budget', _('Will we make budget this month and next?')),
    ('No-shows', _('Are no-shows going up?')),
    ('Data', _('Is the data fresh enough to trust?')),
]

ALSO = [
    ('globe', _('Exchange rates'), _('Report a mixed-currency portfolio in one currency, at your own rates.')),
    ('mail', _('Notifications'), _('Alerts, report notices and announcements to the right people.')),
    ('download', _('Excel in and out'), _('Property setup, mappings, budgets and forecasts as workbooks.')),
    ('phone', _('Installable app'), _('Add ROInsight to a phone, tablet or desktop like a native app.')),
    ('book', _('Help centre'), _('Guides inside the app, written for revenue teams.')),
    ('sparkle', _('AI insights'), _('Plain-language explanations of what changed and why.')),
]

REPORTS = [
    {'id': 'dashboard', 'visual': 'dashboard', 'title': _('Performance dashboard'),
     'text': _('The first screen of the day: revenue, RevPAR, occupancy and ADR against budget, forecast and last year.'),
     'questions': [_('Are we ahead of budget this month?'), _('Which hotel is pulling the group down?'), _('Is every hotel\'s data in?')]},
    {'id': 'stay', 'visual': 'stay', 'title': _('Stay performance'),
     'text': _('Occupancy, ADR and revenue by stay date, room type and property, against last year.'),
     'questions': [_('Which nights are behind last year?'), _('Where is ADR strongest?'), _('How do weekdays compare with weekends?')]},
    {'id': 'booking', 'visual': 'booking', 'title': _('Booking behaviour'),
     'text': _('How and when guests book: pace against the same time last year, lead time and channel.'),
     'questions': [_('Are we picking up faster than last year?'), _('How far ahead do guests book?'), _('Which channel is growing?')]},
    {'id': 'mix', 'visual': 'mix', 'title': _('Mix & sources'),
     'text': _('Segments, rate codes, sources and markets on standard codes, so every hotel is read the same way.'),
     'questions': [_('Which segments drive ADR?'), _('Is wholesale crowding out direct?'), _('What does each rate code really earn?')]},
    {'id': 'booking-insights', 'visual': 'booking_insights', 'title': _('Booking insights'),
     'text': _('How each segment and channel books: room nights, length of stay, lead time, ADR and revenue. Totals only, never single guests.'),
     'questions': [_('Which segment books furthest ahead?'), _('Are stays getting shorter?'), _('Which channel brings the best rate?')]},
]

SOLUTIONS = [
    {'slug': 'hotels', 'icon': 'building', 'visual': 'dashboard',
     'label': _('Hotels'), 'short': _('One property, every number in one place.'),
     'title': _('Revenue and performance reporting for hotels'),
     'h1': _('One hotel. <em>Every number in one place.</em>'),
     'lead': _('Stop rebuilding the same spreadsheet every day. ROInsight has it ready before your first meeting.'),
     'description': _('Hotel performance reporting without spreadsheets: dashboard, pace and pickup, machine-learning forecast and budget, updated daily from your PMS.'),
     'points': [_('A dashboard ready before your first meeting'),
                _('Pace and pickup without exporting from your PMS'),
                _('A forecast you can adjust, and a budget you can track'),
                _('Reports for revenue, sales, finance and operations')],
     'areas': ['topline-financials', 'booking-activity-patterns', 'forecasting-budget', 'segmentation']},
    {'slug': 'hotel-groups', 'icon': 'grid', 'visual': 'mix',
     'label': _('Hotel groups'), 'short': _('Compare properties like for like.'),
     'title': _('Portfolio reporting for hotel groups and management companies'),
     'h1': _('Many properties. <em>The same rules for all.</em>'),
     'lead': _('Every property mapped to the same codes, every number on the same rules. Compare fairly, from one place.'),
     'description': _('Portfolio reporting for hotel groups: one set of standard codes across every property, clusters and portfolios, and like-for-like comparisons.'),
     'points': [_('One set of standard codes across every property'),
                _('Clusters and portfolios that match your organisation'),
                _('Like-for-like comparisons that ignore incomplete data'),
                _('A leaderboard so your best property sets the bar')],
     'areas': ['topline-financials', 'weekly-commercial-meeting', 'distribution', 'benchmarking']},
    {'slug': 'owners', 'icon': 'briefcase', 'visual': 'dashboard',
     'label': _('Owners & asset managers'), 'short': _('Portfolio performance without the spreadsheets.'),
     'title': _('Hotel owner and asset manager reporting'),
     'h1': _('Know how your assets perform, <em>without asking.</em>'),
     'lead': _('Read-only access to the properties you own, with owner packs, outlook and the story behind the numbers.'),
     'description': _('Reporting for hotel owners and asset managers: owner monthly packs, scorecards, outlook and risks, across every asset you own.'),
     'points': [_('Read-only access to the properties you own'),
                _('Performance against budget and last year'),
                _('Portfolio totals, and every property behind them'),
                _('Monthly packs you can send as they are')],
     'areas': ['owner-reporting', 'forecasting-budget', 'profitability-cost', 'topline-financials']},
    {'slug': 'restaurants', 'icon': 'utensils', 'visual': 'mix',
     'label': _('Restaurants & F&B'), 'short': _('Outlets, covers and spend next to the rooms.'),
     'title': _('Restaurant and F&B performance reporting'),
     'h1': _('Covers, checks and spend, <em>next to the rooms.</em>'),
     'lead': _('Restaurants, bars and outlets sit next to your rooms data, so the revenue meeting covers both.'),
     'description': _('Restaurant and F&B reporting for hotels and standalone restaurants: revenue by outlet and meal period, covers, spend per guest and capture rate.'),
     'points': [_('Revenue by outlet and meal period'),
                _('Covers, average check and spend per guest'),
                _('Dining capture from in-house guests'),
                _('Standalone restaurants too: same dashboards, same reports')],
     'areas': ['ancillary-revenue', 'events-catering', 'topline-financials', 'guest-insights']},
]

INTEGRATIONS = [
    ('server', _('Property management systems'), _('Any hotel PMS: reservations, stays, groups, packages, out-of-order rooms and codes. For example Oracle OPERA, V5 and Cloud.')),
    ('utensils', _('Restaurant POS'), _('Outlet sales: covers, checks and revenue by outlet, meal period and item group.')),
    ('coins', _('Finance and ERP'), _('P&L, cost centres and receivables, for profit, cost and cash reports.')),
    ('clock', _('Payroll and rostering'), _('Hours and labour cost, set against the business on the books.')),
    ('trophy', _('Benchmark data'), _('Comp-set share and forward market demand from your benchmark subscription.')),
    ('sliders', _('Rate shopping and reviews'), _('Competitor rates and review scores, next to your own price and demand.')),
    ('download', _('Budgets in Excel'), _('Budgets, forecasts and property setup as Excel workbooks, in and out.')),
    ('megaphone', _('Web and campaign data'), _('Website, campaign and CRM results joined to the stays they produced.')),
]

ONE_DAY = [
    (_('Day 1: set up'), _('We set up a read-only daily export with your team. Nothing is installed in your systems.')),
    (_('Day 1: first load'), _('We load the first file and map your codes to the standard.')),
    (_('Day 2: live'), _('Your dashboard and reports open on your own data.')),
]

DATASETS = [
    ('calendar', _('Reservations and stays'),
     _('One row per reservation per night: stay date, room type, rate code, rate, market segment, source, channel, company or travel agent, adults and children, revenue by department and tax, status, booking and cancellation dates.')),
    ('users', _('Guest profile, without identity'),
     _('Country and city of residence, nationality, gender and loyalty tier, for mix reports. Guests appear as internal profile numbers, never by name.')),
    ('layers', _('Packages'), _('Package code, dates, quantity and price, per reservation.')),
    ('building', _('Group blocks'), _('Block dates, contracted, picked-up and released rooms per night and room type, cut-off dates and rates.')),
    ('trend', _('On-the-books snapshots'), _('A daily snapshot of the business on the books for every future night, kept for pace and pickup.')),
    ('ban', _('Out-of-order rooms'), _('Rooms out of order or out of service, per date and room type.')),
    ('globe', _('Exchange rates'), _('Daily rates per currency, to report in one currency.')),
    ('grid', _('Reference codes'), _('Room types, rate codes, market codes, sources, channels, transaction codes, revenue groups, currencies and countries.')),
]

NOT_COLLECTED = [
    _('Guest names'), _('E-mail addresses'), _('Phone numbers'), _('Street addresses'),
    _('Passport or ID numbers'), _('Card or payment details'), _('Dates of birth'),
]

DIMENSIONS = [
    _('Stay date'), _('Booking date'), _('Snapshot date'), _('Property, cluster and portfolio'), _('Room type and class'),
    _('Rate code'), _('Market segment'), _('Source and origin'), _('Channel'), _('Company and travel agent'),
    _('Country and nationality'), _('Package'), _('Group block'), _('Currency'),
]

MEASURES = [
    _('Room nights'), _('Arrivals and departures'), _('Room revenue'), _('F&B revenue'), _('Other revenue'),
    _('Total revenue'), _('ADR'), _('Occupancy'), _('RevPAR'), _('Cancellations'), _('No-shows'), _('Pickup'),
]

PRICING_POINTS = [
    ('sliders', _('Pay for what you need'), _('Plans are a starting point. Add any analysis, report area or data feed to any plan. You are not locked into a package.')),
    ('shield', _('30-day money-back guarantee'), _('Not happy in the first 30 days? You get your money back.')),
    ('building', _('One property or hundreds'), _('The same platform for a single hotel and a full portfolio. Grow without switching tools.')),
]

# /pricing/ comparison table: what each plan includes. Columns are the plan slugs below, shown when a plan with that
# slug is active. 'in' = included, 'add' = can be added to that plan, 'no' = not offered on that plan.
PLAN_COLUMNS = ['starter', 'essentials', 'professional', 'enterprise']
_ALL, _ESS, _PRO = ('in', 'in', 'in', 'in'), ('add', 'in', 'in', 'in'), ('add', 'add', 'in', 'in')
PLAN_MATRIX = [
    (_('Data and setup'), [
        (_('Daily load from your PMS, with data health'), _ALL),
        (_('Standard code mappings'), _ALL),
        (_('Users and roles by property'), _ALL),
        (_('Excel export on every table'), _ALL),
    ]),
    (_('Everyday analysis'), [
        (_('Performance dashboard'), _ALL),
        (_('Executive Overview'), _ALL),
        (_('Booking Pace & Pickup: pickup, pace, matrix, pricing, lead time'), _ALL),
        (_('Business Mix and Distribution'), _ALL),
    ]),
    (_('Commercial depth'), [
        (_('Accounts & Partners'), _ESS),
        (_('Guest Insights, Loyalty and Source Markets'), _ESS),
        (_('Rooms & Inventory'), _ESS),
        (_('Business intelligence reports on PMS data'), _ESS),
    ]),
    (_('Planning and team'), [
        (_('Budget and forecast versions'), _ESS),
        (_('Presentations and PowerPoint'), _ESS),
        (_('Meeting minutes, activities and strategies'), _ESS),
        (_('Portfolio and cluster comparison'), _ESS),
    ]),
    (_('AI and recommendations'), [
        (_('AI and machine learning forecast'), _PRO),
        (_('Recommendations and alerts after every load'), _PRO),
        (_('AI Agent'), _PRO),
    ]),
    (_('Specialist analysis'), [
        (_('Groups & Blocks, with displacement'), _PRO),
        (_('Events & Catering'), _PRO),
        (_('Cancellations & No-Shows, with cancellation forecast'), _PRO),
        (_('Ancillary & Packages'), _PRO),
    ]),
    (_('Groups and owners'), [
        (_('Property attributes as report dimensions'), ('add', 'add', 'add', 'in')),
        (_('Extra data feeds: POS, finance, payroll, benchmark'), ('add', 'add', 'add', 'in')),
        (_('Custom report groups'), ('add', 'add', 'add', 'in')),
        (_('Owner and asset reporting'), ('add', 'add', 'add', 'in')),
        (_('Onboarding with your team'), ('no', 'no', 'no', 'in')),
    ]),
]


def plan_matrix(plans):
    """The comparison table for the active plans whose slug is in PLAN_COLUMNS, in their order on the page."""
    cols = [p for p in plans if p.slug in PLAN_COLUMNS]
    idx = [PLAN_COLUMNS.index(p.slug) for p in cols]
    return {'plans': cols, 'groups': [(g, [(label, [cells[i] for i in idx]) for label, cells in rows]) for g, rows in PLAN_MATRIX]}


PROMISES = [
    ('check', _('Straight numbers'), _('One set of rules, one answer, for every property.')),
    ('lock', _('Private by design'), _('Read-only collection. No guest names, e-mails or phone numbers.')),
    ('trend', _('Built for what\'s next'), _('AI forecasting today, and more data sources on the way.')),
]
