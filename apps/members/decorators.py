"""View decorators for Member Management."""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse

from .permissions import has_capability


def capability_required(capability):
    """Require an authenticated user with a Members capability."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(), reverse("accounts:login")
                )
            if not has_capability(request.user, capability):
                raise PermissionDenied(
                    "Your role does not have permission for this member action."
                )
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator


def private_no_store(view_func):
    """Prevent browser/proxy caching of member and guardian pages."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        response = view_func(request, *args, **kwargs)
        response["Cache-Control"] = "private, no-store"
        response["Pragma"] = "no-cache"
        return response

    return _wrapped
