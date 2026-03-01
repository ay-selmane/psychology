from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Registration
    path('register/student/', views.register_student, name='register_student'),
    path('register/psychologist/', views.register_psychologist, name='register_psychologist'),

    # Login / Logout
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Profile
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # Public psychologist profile (no login required)
    path('psychologist/<int:pk>/', views.public_psychologist_profile, name='public_psychologist'),
]
