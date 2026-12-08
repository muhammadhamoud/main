from django.urls import path

from . import views

app_name = 'web'

urlpatterns = [
    path('', views.home, name='home'),
    path('platform/', views.platform, name='platform'),
    path('reports/', views.reports, name='reports'),
    path('solutions/', views.solutions, name='solutions'),
    path('security/', views.security, name='security'),
    path('legal/<slug:slug>/', views.page, name='page'),
]
