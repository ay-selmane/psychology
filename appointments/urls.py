from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    # Psychologist
    path('calendar/',                    views.psychologist_calendar,          name='calendar'),
    path('calendar/<str:date_str>/',     views.day_appointments,               name='day_appointments'),
    path('<int:pk>/confirm/',            views.confirm_appointment,            name='confirm'),
    path('<int:pk>/cancel-psych/',       views.cancel_appointment_psychologist, name='cancel_psych'),
    path('schedule/<uuid:student_pk>/',  views.schedule_appointment,           name='schedule'),
    # Student
    path('my/',                          views.my_appointments,                name='my_appointments'),
    path('propose/<uuid:psychologist_pk>/', views.propose_appointment,         name='propose'),
    path('<int:pk>/cancel/',             views.cancel_appointment,             name='cancel'),
]
