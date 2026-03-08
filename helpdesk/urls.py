from django.urls import path
from . import views

app_name = 'helpdesk'

urlpatterns = [
    # Student
    path('request/new/',            views.create_request,       name='create_request'),
    path('my-requests/',            views.my_requests,          name='my_requests'),
    path('history/',                views.my_history,           name='my_history'),
    # Psychologist
    path('inbox/',                  views.inbox,                name='inbox'),
    path('request/<int:pk>/claim/', views.claim_request,        name='claim_request'),
    path('consultations/',          views.consultation_history, name='consultation_history'),
    # Shared
    path('request/<int:pk>/',       views.request_detail,       name='request_detail'),
    path('request/<int:pk>/close/', views.close_request,        name='close_request'),
    # Notifications
    path('notifications/mark-all-read/',        views.mark_all_read,           name='mark_all_read'),
    path('notifications/<int:pk>/read/',        views.mark_notification_read,  name='mark_notification_read'),
]
