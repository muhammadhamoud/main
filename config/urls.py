from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

from apps.web import seo_views
from apps.web.sitemaps import SITEMAPS

admin.site.site_header = 'Zyenth website'
admin.site.site_title = 'Zyenth website'
admin.site.index_title = 'Manage the website'

handler404 = 'apps.web.views.page_not_found'
handler500 = 'apps.web.views.server_error'

# Not translated: files read by crawlers and the admin.
urlpatterns = [
    path(settings.ADMIN_PATH, admin.site.urls),
    path('robots.txt', seo_views.robots_txt, name='robots'),
    path('llms.txt', seo_views.llms_txt, name='llms'),
    path('llms-full.txt', seo_views.llms_full_txt, name='llms-full'),
    path('.well-known/security.txt', seo_views.security_txt, name='security-txt'),
    path('site.webmanifest', seo_views.webmanifest, name='webmanifest'),
    path('sitemap.xml', sitemap, {'sitemaps': SITEMAPS}, name='django.contrib.sitemaps.views.sitemap'),
    path('healthz', seo_views.healthz, name='healthz'),
    path('favicon.ico', RedirectView.as_view(url=settings.STATIC_URL + 'img/favicon.ico', permanent=True)),
]

# Pages in three languages: English at the root, /ar/ and /fr/.
urlpatterns += i18n_patterns(
    path('blog/', include('apps.blog.urls')),
    path('', include('apps.leads.urls')),
    path('', include('apps.web.urls')),
    prefix_default_language=False,
)

if settings.SERVE_MEDIA:
    urlpatterns.append(re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}))
