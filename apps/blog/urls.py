from django.urls import path

from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.post_list, name='list'),
    path('feed/', views.LatestPostsFeed(), name='feed'),
    path('category/<slug:slug>/', views.category, name='category'),
    path('<str:slug>.md', views.markdown_source, name='markdown'),
    path('<str:slug>/', views.detail, name='detail'),
]
