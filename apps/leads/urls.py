from django.urls import path

from . import views

app_name = 'leads'

urlpatterns = [
    path('demo/', views.demo, name='demo'),
    path('contact/', views.contact, name='contact'),
    path('thanks/', views.thanks, name='thanks'),
]
