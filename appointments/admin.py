from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ('date', 'time', 'student', 'psychologist', 'status', 'initiated_by')
    list_filter   = ('status', 'initiated_by', 'date')
    search_fields = ('student__email', 'psychologist__email')
