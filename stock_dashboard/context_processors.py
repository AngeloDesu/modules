from .models import SupplierEvaluation


def unread_notifications_count(request):
    """Return count of unread supplier evaluation notifications for templates."""
    try:
        count = SupplierEvaluation.objects.filter(read=False).count()
    except Exception:
        count = 0
    return {'unread_notifications_count': count}
