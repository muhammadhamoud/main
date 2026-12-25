from django.urls import path

from . import views

app_name = 'web'

# Keyword URLs, one page per subject (SEO): /platform/ai-forecasting/, /reports/booking-activity-patterns/, ...
urlpatterns = [
    path('', views.home, name='home'),
    path('platform/', views.platform, name='platform'),
    path('ai/', views.ai, name='ai'),
    path('platform/<slug:slug>/', views.feature, name='feature'),
    path('analysis/', views.analysis_list, name='analyses'),
    path('analysis/<slug:slug>/', views.analysis_detail, name='analysis'),
    path('reports/', views.reports, name='reports'),
    path('reports/<slug:slug>/', views.report_area, name='report_area'),
    path('reports/<slug:area>/<slug:report>/', views.report_guide, name='report_guide'),
    path('solutions/', views.solutions, name='solutions'),
    path('solutions/<slug:slug>/', views.solution, name='solution'),
    path('integrations/', views.integrations, name='integrations'),
    path('pricing/', views.pricing, name='pricing'),
    path('data-we-collect/', views.data_collected, name='data'),
    path('security/', views.security, name='security'),
    path('about/', views.about, name='about'),
    path('legal/<slug:slug>/', views.page, name='page'),
]
