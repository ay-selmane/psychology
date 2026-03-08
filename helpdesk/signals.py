from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse

from .models import HelpRequest, Message, Notification


@receiver(post_save, sender=Message)
def notify_on_new_message(sender, instance, created, **kwargs):
    """When a message is sent, notify the other party in the conversation."""
    if not created:
        return

    req    = instance.request
    sender_user = instance.sender
    verb   = f"New reply on \"{req.subject}\""
    link   = reverse('helpdesk:request_detail', args=[req.pk])

    # Determine recipient: the other side
    if sender_user == req.student:
        # Student replied → notify assigned psychologist (if any)
        if req.psychologist:
            Notification.objects.create(
                recipient=req.psychologist,
                verb=verb,
                link=link,
            )
    else:
        # Psychologist replied → notify the student
        Notification.objects.create(
            recipient=req.student,
            verb=verb,
            link=link,
        )


@receiver(post_save, sender=HelpRequest)
def notify_on_new_request(sender, instance, created, **kwargs):
    """When a new request is submitted, notify all psychologists."""
    if not created:
        return

    from accounts.models import User
    link  = reverse('helpdesk:request_detail', args=[instance.pk])
    verb  = f"New help request: \"{instance.subject}\""

    psychologists = User.objects.filter(role=User.Role.PSYCHOLOGIST, is_active=True)
    notifications = [
        Notification(recipient=psy, verb=verb, link=link)
        for psy in psychologists
    ]
    Notification.objects.bulk_create(notifications)
