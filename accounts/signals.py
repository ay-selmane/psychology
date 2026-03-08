from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, StudentProfile, PsychologistProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Auto-create the appropriate profile when a student or psychologist user is saved."""
    if instance.role == User.Role.STUDENT:
        StudentProfile.objects.get_or_create(
            user=instance,
            defaults={'full_name': instance.email.split('@')[0]},
        )
    elif instance.role == User.Role.PSYCHOLOGIST:
        PsychologistProfile.objects.get_or_create(
            user=instance,
            defaults={'full_name': instance.email.split('@')[0]},
        )
