from django.urls import path
from . import views

app_name = 'feed'

urlpatterns = [
    # Public
    path('', views.feed_list, name='feed_list'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),

    # Psychologist only
    path('post/new/', views.post_create, name='post_create'),
    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('post/<int:pk>/delete/', views.post_delete, name='post_delete'),
    path('my-posts/', views.my_posts, name='my_posts'),
]
