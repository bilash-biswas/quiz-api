# users/middleware.py
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin

class UpdateLastActiveMiddleware(MiddlewareMixin):
    """
    Update user's last_active field on each request
    """
    def process_request(self, request):
        if request.user.is_authenticated:
            # Update last_active field
            request.user.last_active = timezone.now()
            request.user.save(update_fields=['last_active'])