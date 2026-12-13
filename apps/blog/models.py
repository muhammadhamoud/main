"""Blog: posts in Markdown, one row per language. Versions of the same article share a translation_key, which
links them (hreflang and the language switcher). Posts come from the admin or from content/blog/<lang>/*.md
(`manage.py import_content`); both end up as rows here."""
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone, translation

from apps.web.markdown import headings, reading_minutes, render_markdown

LANGUAGE_CHOICES = [(code, name) for code, name in settings.LANGUAGES]


class Category(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField('Name (English)', max_length=80)
    name_ar = models.CharField('Name (Arabic)', max_length=80, blank=True)
    name_fr = models.CharField('Name (French)', max_length=80, blank=True)
    description = models.CharField(max_length=200, blank=True)
    order = models.PositiveSmallIntegerField(default=10)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

    @property
    def label(self):
        lang = translation.get_language() or 'en'
        return getattr(self, f'name_{lang}', '') or self.name


class Author(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    role = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='authors/', blank=True)
    linkedin_url = models.URLField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Post(models.Model):
    DRAFT, PUBLISHED = 'draft', 'published'
    STATUSES = [(DRAFT, 'Draft'), (PUBLISHED, 'Published')]

    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')
    translation_key = models.SlugField(max_length=120, blank=True,
                                       help_text='Same value on every language version of one article. Empty = the slug.')
    slug = models.SlugField(max_length=120, allow_unicode=True)
    title = models.CharField(max_length=160)
    seo_title = models.CharField(max_length=70, blank=True, help_text='Optional shorter title for search results '
                                 '(about 60 characters). Empty = the title.')
    description = models.CharField(max_length=220, help_text='One or two sentences: the search result text and the card summary.')
    body = models.TextField(help_text='Markdown. Use ## for sections (they make the table of contents).')
    body_html = models.TextField(editable=False, blank=True)
    cover = models.ImageField(upload_to='blog/', blank=True, help_text='1600 × 900 or wider. Empty = a branded cover.')
    cover_alt = models.CharField(max_length=200, blank=True)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name='posts')
    author = models.ForeignKey(Author, null=True, blank=True, on_delete=models.SET_NULL, related_name='posts')
    tags = models.CharField(max_length=200, blank=True, help_text='Comma separated.')
    status = models.CharField(max_length=10, choices=STATUSES, default=DRAFT)
    published_at = models.DateTimeField(default=timezone.now, help_text='A future date schedules the post.')
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    featured = models.BooleanField(default=False, help_text='Shown first on the blog page.')
    noindex = models.BooleanField(default=False, help_text='Keep out of search engines, the sitemap and llms.txt.')
    reading_time = models.PositiveSmallIntegerField(default=1, editable=False)
    source_path = models.CharField(max_length=240, blank=True, editable=False,
                                   help_text='The Markdown file it was imported from, if any.')
    source_hash = models.CharField(max_length=64, blank=True, editable=False)

    class Meta:
        ordering = ['-featured', '-published_at']
        constraints = [models.UniqueConstraint(fields=['language', 'slug'], name='post_language_slug')]
        indexes = [models.Index(fields=['language', 'status', 'published_at'])]

    def __str__(self):
        return f'{self.title} ({self.language})'

    def save(self, *args, **kwargs):
        if not self.translation_key:
            self.translation_key = self.slug[:120]
        self.body_html = render_markdown(self.body)
        self.reading_time = reading_minutes(self.body)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        with translation.override(self.language):
            return reverse('blog:detail', args=[self.slug])

    @property
    def is_live(self):
        return self.status == self.PUBLISHED and self.published_at <= timezone.now()

    @property
    def toc(self):
        return headings(self.body)

    @property
    def tag_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    @classmethod
    def published(cls):
        return cls.objects.filter(status=cls.PUBLISHED, published_at__lte=timezone.now()).select_related('category', 'author')

    @classmethod
    def listed(cls, lang=None):
        """Posts for the blog page in `lang`: its own posts, plus English posts it has no version of yet."""
        lang = lang or translation.get_language() or 'en'
        qs = cls.published().filter(noindex=False)
        if lang == 'en':
            return qs.filter(language='en')
        own_keys = qs.filter(language=lang).values('translation_key')
        return qs.filter(Q(language=lang) | Q(language='en') & ~Q(translation_key__in=own_keys))

    def translations(self):
        return Post.published().filter(translation_key=self.translation_key).exclude(pk=self.pk)

    def related(self, n=3):
        qs = Post.listed(self.language).exclude(translation_key=self.translation_key)
        same = list(qs.filter(category=self.category)[:n]) if self.category_id else []
        if len(same) < n:
            same += list(qs.exclude(pk__in=[p.pk for p in same])[:n - len(same)])
        return same
