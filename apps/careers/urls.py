from django.urls import path

from . import views

app_name = 'careers'

urlpatterns = [
    path('', views.careers, name='list'),
    path('thanks/', views.thanks, name='thanks'),
    path('<slug:slug>/', views.job, name='job'),
]
