from django.db import models
from django.conf import settings


class HelpRequest(models.Model):

    class Category(models.TextChoices):
        ACADEMIC   = 'academic',   'Academic Stress'
        ANXIETY    = 'anxiety',    'Anxiety'
        DEPRESSION = 'depression', 'Depression'
        SOCIAL     = 'social',     'Social Issues'
        PERSONAL   = 'personal',   'Personal Matters'
        OTHER      = 'other',      'Other'

    class Status(models.TextChoices):
        OPEN        = 'open',        'Open'
        IN_PROGRESS = 'in_progress', 'In Progress'
        CLOSED      = 'closed',      'Closed'

    student     = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='help_requests',
        limit_choices_to={'role': 'student'},
    )
    psychologist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_requests',
        limit_choices_to={'role': 'psychologist'},
    )
    category   = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    subject    = models.CharField(max_length=200)
    body       = models.TextField()
    status     = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"[{self.get_status_display()}] {self.subject} — {self.student.email}"

    @property
    def unread_count_for(self):
        """Helper used in templates: request.unread_count_for"""
        return self.messages.filter(is_read=False).count()


class Message(models.Model):
    request    = models.ForeignKey(HelpRequest, on_delete=models.CASCADE, related_name='messages')
    sender     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    body       = models.TextField()
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message by {self.sender.email} on '{self.request.subject}'"


class Notification(models.Model):
    recipient  = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    verb       = models.CharField(max_length=255)   # e.g. "New reply on 'Exam stress'"
    link       = models.CharField(max_length=500, blank=True)  # URL to redirect to
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notif for {self.recipient.email}: {self.verb}"
