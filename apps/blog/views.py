from django.conf import settings
from django.contrib.syndication.views import Feed
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET

from apps.web.views import public, render_page

from .models import Category, Post


def _list(request, category=None):
    qs = Post.listed()
    if category:
        qs = qs.filter(category=category)
    q = request.GET.get('q', '').strip()[:80]
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(tags__icontains=q))
    page = Paginator(qs, 12).get_page(request.GET.get('page'))
    title = category.label if category else _('Blog')
    crumbs = [(_('Blog'), None)] if not category else [(_('Blog'), 'blog:list'), (category.label, None)]
    return render_page(
        request, 'blog/list.html',
        title=title,
        description=(category.description if category and category.description else
                     _('Revenue management, hotel data and Opera, explained without jargon.')),
        crumbs=crumbs, page_obj=page, posts=page.object_list, category=category, q=q,
        categories=Category.objects.filter(posts__in=Post.listed()).distinct(),
        featured=None if (category or q or page.number > 1) else next((p for p in page.object_list if p.featured), None),
        noindex=bool(q) or page.number > 1,
    )


@require_GET
@public
def post_list(request):
    return _list(request)


@require_GET
@public
def category(request, slug):
    return _list(request, get_object_or_404(Category, slug=slug))


def _get_post(request, slug):
    lang = translation.get_language()
    post = Post.objects.select_related('category', 'author').filter(slug=slug, language=lang).first()
    if post is None and lang != 'en':
        # An English post opened under /ar/ or /fr/ (listed there because it has no translation yet).
        post = Post.objects.select_related('category', 'author').filter(slug=slug, language='en').first()
    if post is None or (not post.is_live and not request.user.is_staff):
        raise Http404
    return post


@require_GET
def detail(request, slug):
    post = _get_post(request, slug)
    translations = list(post.translations())
    versions = {t.language: t.get_absolute_url() for t in translations}
    versions[post.language] = post.get_absolute_url()
    # The language menu goes to the article's own versions, else to that language's blog page.
    current = translation.get_language()
    languages = []
    for code, _name in settings.LANGUAGES:
        with translation.override(code):
            url = versions.get(code) or reverse('blog:list')
        languages.append({'code': code, 'name': settings.LANGUAGE_NATIVE[code], 'url': url,
                          'absolute': settings.SITE_URL + url, 'current': code == current})
    response = render_page(
        request, 'blog/detail.html', title=post.title, description=post.description,
        crumbs=[(_('Blog'), 'blog:list')] + ([(post.category.label, ('blog:category', post.category.slug))] if post.category else []),
        post=post, translations=translations, related=post.related(),
        noindex=post.noindex or not post.is_live, og_type='article',
        canonical_url=settings.SITE_URL + post.get_absolute_url(), languages=languages,
        page_image=post.cover.url if post.cover else None,
    )
    response['Cache-Control'] = 'public, max-age=300' if post.is_live else 'private, no-store'
    return response


@require_GET
def markdown_source(request, slug):
    """The post as Markdown (for AI assistants and readers that want the plain text)."""
    post = _get_post(request, slug)
    if not post.is_live:
        raise Http404
    head = f'# {post.title}\n\n> {post.description}\n\nSource: {settings.SITE_URL}{post.get_absolute_url()}\n' \
           f'Published: {post.published_at:%Y-%m-%d} · Updated: {post.updated_at:%Y-%m-%d}\n\n'
    return HttpResponse(head + post.body, content_type='text/markdown; charset=utf-8')


class LatestPostsFeed(Feed):
    def title(self):
        return _('Zyenth blog')

    def link(self):
        from django.urls import reverse
        return reverse('blog:list')

    def description(self):
        return _('Revenue management, hotel data and Opera, explained without jargon.')

    def items(self):
        return Post.published().filter(language=translation.get_language(), noindex=False)[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.description

    def item_pubdate(self, item):
        return item.published_at

    def item_updateddate(self, item):
        return item.updated_at

    def item_author_name(self, item):
        return item.author.name if item.author else 'Zyenth'

    def item_categories(self, item):
        return item.tag_list
