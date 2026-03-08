from .models import Notification


def notifications(request):
    if request.user.is_authenticated:
        unread_qs = Notification.objects.filter(recipient=request.user, is_read=False)
        return {
            'unread_notifications': unread_qs[:10],
            'unread_notif_count': unread_qs.count(),
        }
    return {}
