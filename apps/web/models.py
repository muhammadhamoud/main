"""What the site team edits in the admin besides the blog: site settings, FAQs, Markdown pages (legal and others),
SEO overrides per page, and customer proof (logos, testimonials). Customer sections stay hidden until they hold
something real: the site never shows placeholder logos or quotes."""
from django.conf import settings
from django.core.cache import cache
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import translation

from .markdown import render_markdown

LANGUAGE_CHOICES = [(code, name) for code, name in settings.LANGUAGES]
SETTINGS_CACHE_KEY = 'web:site-settings'


class SiteSettings(models.Model):
    """One row (pk 1): contact details, social links, verification codes, the announcement bar."""
    company_name = models.CharField(max_length=80, default='ROInsight')
    legal_name = models.CharField(max_length=160, blank=True, default='ROI Technology LLC', help_text='Registered company name, shown in the footer and legal pages.')
    contact_email = models.EmailField(default='support@roinsight.com')
    sales_email = models.EmailField(default='support@roinsight.com', help_text='Also receives a copy of every demo request and contact message.')
    phone = models.CharField(max_length=40, blank=True, default='+971 50 325 0175')
    address = models.CharField(max_length=240, blank=True, default='Wasl Port, Jumeirah Street, Dubai, United Arab Emirates')
    linkedin_url = models.URLField(blank=True)
    x_url = models.URLField('X (Twitter) URL', blank=True)
    youtube_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    registration = models.CharField(max_length=160, blank=True, default='Trade licence No. 1208878', help_text='Trade licence or company number, shown in the footer.')
    careers_email = models.EmailField(blank=True, help_text='Receives a notice of every job application. Empty = the contact e-mail.')

    announcement_en = models.CharField('Announcement (English)', max_length=160, blank=True,
                                       help_text='A thin bar above the menu. Empty = no bar.')
    announcement_ar = models.CharField('Announcement (Arabic)', max_length=160, blank=True)
    announcement_fr = models.CharField('Announcement (French)', max_length=160, blank=True)
    announcement_url = models.CharField(max_length=240, blank=True, help_text='Link of the announcement (path such as /blog/… or a full URL).')

    default_og_image = models.ImageField(upload_to='seo/', blank=True,
                                         help_text='Picture shown when a page is shared (1200 × 630). Empty = the built-in one.')
    google_site_verification = models.CharField(max_length=120, blank=True)
    bing_site_verification = models.CharField(max_length=120, blank=True)
    plausible_domain = models.CharField(max_length=120, blank=True,
                                        help_text='Cookie-free analytics (plausible.io). Empty = no analytics script.')

    class Meta:
        verbose_name = verbose_name_plural = 'Site settings'

    def __str__(self):
        return 'Site settings'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
        cache.delete(SETTINGS_CACHE_KEY)

    @classmethod
    def load(cls):
        obj = cache.get(SETTINGS_CACHE_KEY)
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
            cache.set(SETTINGS_CACHE_KEY, obj, 300)
        return obj

    def announcement(self, lang):
        return getattr(self, f'announcement_{lang}', '') or ''

    @property
    def social_links(self):
        return [(name, url) for name, url in (('LinkedIn', self.linkedin_url), ('X', self.x_url), ('Instagram', self.instagram_url),
                                              ('Facebook', self.facebook_url), ('YouTube', self.youtube_url)) if url]


class Faq(models.Model):
    PAGES = [('home', 'Home'), ('platform', 'Platform'), ('reports', 'Reports'), ('solutions', 'Solutions'),
             ('integrations', 'Integrations'), ('pricing', 'Pricing'), ('data', 'Data we collect'), ('security', 'Security'),
             ('about', 'About'), ('ai', 'AI'), ('analysis', 'Analysis'), ('careers', 'Careers'), ('demo', 'Book a demo'), ('contact', 'Contact'),
             *[(f'platform-{s}', f'Platform: {s}') for s in ('dashboard', 'insights', 'bi-reporting', 'ai-forecasting', 'code-mappings',
                                                              'data-health', 'users-access', 'presentations',
                                                              'meetings', 'strategy')],
             *[(f'solutions-{s}', f'Solutions: {s}') for s in ('hotels', 'hotel-groups', 'owners', 'restaurants')]]
    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')
    page = models.CharField(max_length=40, choices=PAGES, default='home')
    question = models.CharField(max_length=200)
    answer = models.TextField(help_text='Markdown. Keep it to two or three sentences.')
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['page', 'order', 'id']
        verbose_name = 'FAQ'

    def __str__(self):
        return self.question

    @property
    def answer_html(self):
        return render_markdown(self.answer)

    @classmethod
    def for_page(cls, page):
        """The page's FAQs in the visitor's language. No fallback to English: a page never mixes languages."""
        lang = (translation.get_language() or 'en').split('-')[0]
        return list(cls.objects.filter(page=page, is_active=True, language=lang))


class Page(models.Model):
    """A Markdown page at /legal/<slug>/ (privacy, terms, cookies, ...). One row per language."""
    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')
    slug = models.SlugField(max_length=80)
    title = models.CharField(max_length=160)
    description = models.CharField(max_length=200, blank=True, help_text='Search result text (up to about 160 characters).')
    body = models.TextField(help_text='Markdown.')
    body_html = models.TextField(editable=False, blank=True)
    is_published = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=True)
    footer_order = models.PositiveSmallIntegerField(default=10)
    source_hash = models.CharField(max_length=64, blank=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['footer_order', 'title']
        constraints = [models.UniqueConstraint(fields=['language', 'slug'], name='page_language_slug')]

    def __str__(self):
        return f'{self.title} ({self.language})'

    def save(self, *args, **kwargs):
        self.body_html = render_markdown(self.body)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        with translation.override(self.language):
            return reverse('web:page', args=[self.slug])

    TOKENS = ('legal_name', 'company_name', 'address', 'registration', 'contact_email', 'sales_email', 'careers_email', 'phone')

    @classmethod
    def fill_company(cls, text, site, html=True):
        """Replaces [[legal_name]], [[address]], [[registration]], [[contact_email]], ... with the values in Site
        settings, so legal pages never hard-code company details. An empty setting shows as a dash."""
        from django.utils.html import escape
        for token in cls.TOKENS:
            value = getattr(site, token, '') or ''
            if token == 'legal_name':
                value = value or site.company_name
            if token == 'careers_email':
                value = value or site.contact_email
            text = text.replace(f'[[{token}]]', (escape(value) if html else value) if value else '—')
        return text

    def html_with_company(self, site):
        return self.fill_company(self.body_html, site)

    @classmethod
    def get_for(cls, slug, lang):
        qs = cls.objects.filter(slug=slug, is_published=True)
        return qs.filter(language=lang).first() or qs.filter(language='en').first()

    @classmethod
    def footer_pages(cls, lang):
        rows = {p.slug: p for p in cls.objects.filter(is_published=True, show_in_footer=True, language='en')}
        rows.update({p.slug: p for p in cls.objects.filter(is_published=True, show_in_footer=True, language=lang)})
        return sorted(rows.values(), key=lambda p: (p.footer_order, p.title))


class SeoOverride(models.Model):
    """Replaces the built-in title / description of one page, for one language or all of them."""
    path = models.CharField(max_length=240, help_text='Path without the language prefix, e.g. / or /platform/ or /blog/.')
    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, blank=True, help_text='Empty = every language.')
    title = models.CharField(max_length=70, blank=True, help_text='Up to about 60 characters. The brand is added at the end.')
    description = models.CharField(max_length=200, blank=True, help_text='Up to about 160 characters.')
    og_image = models.ImageField(upload_to='seo/', blank=True)
    noindex = models.BooleanField(default=False, help_text='Ask search engines not to list this page.')

    class Meta:
        verbose_name = 'SEO override'
        ordering = ['path', 'language']
        constraints = [models.UniqueConstraint(fields=['path', 'language'], name='seo_path_language')]

    def __str__(self):
        return f'{self.path} ({self.language or "all"})'

    def save(self, *args, **kwargs):
        self.path = '/' + self.path.strip().strip('/') + ('/' if self.path.strip().strip('/') else '')
        super().save(*args, **kwargs)
        cache.delete('web:seo-overrides')

    @classmethod
    def find(cls, path, lang):
        rows = cache.get('web:seo-overrides')
        if rows is None:
            rows = {(o.path, o.language): o for o in cls.objects.all()}
            cache.set('web:seo-overrides', rows, 300)
        return rows.get((path, lang)) or rows.get((path, ''))


class CustomerLogo(models.Model):
    name = models.CharField(max_length=120)
    logo = models.FileField(upload_to='customers/', help_text='SVG or PNG on a transparent background; shown in grey.')
    url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')
    quote = models.TextField(max_length=400)
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    company = models.CharField(max_length=120, blank=True)
    photo = models.ImageField(upload_to='testimonials/', blank=True)
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.name}, {self.company}'

    @classmethod
    def current(cls):
        lang = translation.get_language() or 'en'
        rows = list(cls.objects.filter(is_active=True, language=lang))
        return rows or list(cls.objects.filter(is_active=True, language='en'))


class Plan(models.Model):
    """A pricing plan on /pricing/. English fields are required; Arabic and French fall back to English when empty.
    A fixed-price plan shows its price, or no price line while the price is empty. Only a quote plan (Enterprise)
    shows the price note ("Talk to us") instead of a price."""
    PERIODS = [('month', 'per month'), ('year', 'per year'), ('once', 'one-off')]
    PRICING = [('fixed', 'Fixed price'), ('quote', 'Custom quote ("Talk to us")')]
    slug = models.SlugField(max_length=40, unique=True)
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    highlighted = models.BooleanField(default=False, help_text='Shown as the recommended plan.')
    name = models.CharField(max_length=60)
    name_ar = models.CharField(max_length=60, blank=True)
    name_fr = models.CharField(max_length=60, blank=True)
    tagline = models.CharField(max_length=140, blank=True)
    tagline_ar = models.CharField(max_length=140, blank=True)
    tagline_fr = models.CharField(max_length=140, blank=True)
    pricing = models.CharField(max_length=8, choices=PRICING, default='fixed',
                               help_text='Fixed price: shows the price (or nothing while it is empty). '
                                         'Custom quote: shows the price note, for Enterprise.')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                validators=[MinValueValidator(0)], help_text='Leave empty until the price is set.')
    price_from = models.BooleanField('Starting price', default=False, help_text='Shows "From" before the price.')
    currency = models.CharField(max_length=3, default='USD')
    period = models.CharField(max_length=8, choices=PERIODS, default='month')
    price_unit = models.CharField(max_length=60, blank=True, help_text='e.g. "per property". Shown after the period.')
    price_unit_ar = models.CharField(max_length=60, blank=True)
    price_unit_fr = models.CharField(max_length=60, blank=True)
    price_note = models.CharField(max_length=60, blank=True, help_text='Custom quote plans only. Empty = "Talk to us".')
    price_note_ar = models.CharField(max_length=60, blank=True)
    price_note_fr = models.CharField(max_length=60, blank=True)
    features = models.TextField(blank=True, help_text='One feature per line.')
    features_ar = models.TextField(blank=True)
    features_fr = models.TextField(blank=True)
    cta_label = models.CharField(max_length=40, blank=True, help_text='Button text. Empty = "Book a demo".')
    cta_label_ar = models.CharField(max_length=40, blank=True)
    cta_label_fr = models.CharField(max_length=40, blank=True)
    cta_url = models.CharField(max_length=240, blank=True, help_text='Empty = the demo form.')

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.pricing == 'quote' and self.price is not None:
            raise ValidationError({'price': 'A custom quote plan has no price. Clear it, or choose "Fixed price".'})

    @property
    def is_quote(self):
        return self.pricing == 'quote'

    @property
    def shows_price(self):
        return self.pricing == 'fixed' and self.price is not None

    def tr(self, field):
        lang = (translation.get_language() or 'en').split('-')[0]
        return (getattr(self, f'{field}_{lang}', '') if lang != 'en' else '') or getattr(self, field)

    @property
    def label(self):
        return self.tr('name')

    @property
    def tagline_text(self):
        return self.tr('tagline')

    @property
    def unit_text(self):
        return self.tr('price_unit')

    @property
    def note_text(self):
        return self.tr('price_note')

    @property
    def period_text(self):
        from django.utils.translation import gettext as _
        return {'month': _('per month'), 'year': _('per year'), 'once': _('one-off')}[self.period]

    @property
    def cta_text(self):
        from django.utils.translation import gettext as _
        return self.tr('cta_label') or _('Book a demo')

    @property
    def cta_href(self):
        return self.cta_url or reverse('leads:demo')

    @property
    def feature_list(self):
        return [line.strip(' -•') for line in self.tr('features').splitlines() if line.strip(' -•')]


class Translated:
    """English fields are required; `<field>_ar` and `<field>_fr` fall back to English when empty (as Plan does)."""

    def tr(self, field):
        lang = (translation.get_language() or 'en').split('-')[0]
        return (getattr(self, f'{field}_{lang}', '') if lang != 'en' else '') or getattr(self, field)


class TeamMember(Translated, models.Model):
    """A person on the About page. The team section stays hidden until at least one active member exists."""
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, help_text='Job title, e.g. "Head of Revenue Management".')
    role_ar = models.CharField(max_length=120, blank=True)
    role_fr = models.CharField(max_length=120, blank=True)
    bio = models.CharField(max_length=300, blank=True, help_text='One or two sentences. Optional.')
    bio_ar = models.CharField(max_length=300, blank=True)
    bio_fr = models.CharField(max_length=300, blank=True)
    photo = models.ImageField(upload_to='team/', blank=True, help_text='Square, at least 400 × 400. Empty = initials.')
    linkedin_url = models.URLField('LinkedIn profile', blank=True)
    email = models.EmailField(blank=True, help_text='Shown on the site. Leave empty to hide.')
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.name}, {self.role}'

    @property
    def initials(self):
        return ''.join(part[0] for part in self.name.split()[:2]).upper()

    @property
    def role_text(self):
        return self.tr('role')

    @property
    def bio_text(self):
        return self.tr('bio')


class Office(Translated, models.Model):
    """An office on the About and Contact pages. Hidden until at least one active office exists."""
    city = models.CharField(max_length=80)
    city_ar = models.CharField(max_length=80, blank=True)
    city_fr = models.CharField(max_length=80, blank=True)
    country = models.CharField(max_length=80)
    country_ar = models.CharField(max_length=80, blank=True)
    country_fr = models.CharField(max_length=80, blank=True)
    address = models.CharField(max_length=240, blank=True, help_text='Building, street, area.')
    address_ar = models.CharField(max_length=240, blank=True)
    address_fr = models.CharField(max_length=240, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    map_url = models.URLField('Map link', blank=True, help_text='A Google Maps (or other) link to the office.')
    is_headquarters = models.BooleanField('Headquarters', default=False)
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-is_headquarters', 'order', 'city']

    def __str__(self):
        return f'{self.city}, {self.country}'

    @property
    def city_text(self):
        return self.tr('city')

    @property
    def country_text(self):
        return self.tr('country')

    @property
    def address_text(self):
        return self.tr('address')

    @classmethod
    def active(cls):
        return list(cls.objects.filter(is_active=True))


class Partner(models.Model):
    """A partner logo on the About page, grouped by kind. The partners section stays hidden until one is active.
    Without a URL the logo is shown without a link."""
    KINDS = [('systems', 'Systems'), ('booking-engines', 'Booking engines'), ('solutions', 'Solutions'), ('hotels', 'Hotels')]
    name = models.CharField(max_length=120, help_text='Used as the logo\'s alt text.')
    kind = models.CharField('Group', max_length=20, choices=KINDS, default='systems')
    logo = models.FileField(upload_to='partners/', help_text='SVG or PNG on a transparent background, about 240 × 80.')
    url = models.URLField('Website', blank=True, help_text='Empty = the logo is not a link.')
    order = models.PositiveSmallIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['kind', 'order', 'name']

    def __str__(self):
        return f'{self.name} ({self.get_kind_display()})'

    @classmethod
    def groups(cls):
        """[(label, [partners])] in the order of KINDS, only groups that have an active partner."""
        from django.utils.translation import gettext as _
        labels = {'systems': _('Systems'), 'booking-engines': _('Booking engines'), 'solutions': _('Solutions'),
                  'hotels': _('Hotels')}
        rows = list(cls.objects.filter(is_active=True))
        return [(labels[k], [p for p in rows if p.kind == k]) for k, _x in cls.KINDS if any(p.kind == k for p in rows)]
