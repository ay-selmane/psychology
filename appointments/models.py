from django.db import models
from django.conf import settings


class Appointment(models.Model):

    class Status(models.TextChoices):
        PENDING   = 'pending',   'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'

    class InitiatedBy(models.TextChoices):
        STUDENT      = 'student',      'Student'
        PSYCHOLOGIST = 'psychologist', 'Psychologist'

    psychologist = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='psychologist_appointments',
        limit_choices_to={'role': 'psychologist'},
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='student_appointments',
        limit_choices_to={'role': 'student'},
    )
    help_request = models.ForeignKey(
        'helpdesk.HelpRequest', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='appointments',
    )
    date         = models.DateField()
    time         = models.TimeField(null=True, blank=True)
    status       = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    initiated_by = models.CharField(max_length=20, choices=InitiatedBy.choices, default=InitiatedBy.STUDENT)
    note         = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'time']

    def __str__(self):
        return f"{self.date} — {self.student.email} with {self.psychologist.email} [{self.get_status_display()}]"
