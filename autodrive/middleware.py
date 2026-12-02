from django.utils import timezone
from .models import UserProfile


class SessionActivityMiddleware:
    """Keep lightweight visit and last-activity metadata in Django's server-side session."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith("/static/"):
            request.session["page_visits"] = request.session.get("page_visits", 0) + 1
            request.session["last_activity"] = timezone.now().isoformat()
            if request.user.is_authenticated:
                request.session["session_username"] = request.user.username
                if request.user.is_superuser:
                    request.session["session_role"] = "ADMIN"
                else:
                    try:
                        request.session["session_role"] = request.user.profile.role
                    except UserProfile.DoesNotExist:
                        request.session["session_role"] = "CUSTOMER"
        return self.get_response(request)
