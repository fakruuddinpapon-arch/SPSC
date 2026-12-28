from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse

from .permissions import can_access_management


def management_required(view_func):
    """Require an authenticated user whose role can open the management shell."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("accounts:login"))
        if not can_access_management(request.user):
            raise PermissionDenied("You do not have permission to open the management area.")
        return view_func(request, *args, **kwargs)

    return _wrapped
