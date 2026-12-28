from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.urls import reverse

from .forms import SpscAuthenticationForm
from .permissions import can_access_management

LOGIN_MAX_ATTEMPTS = 5
LOGIN_LOCKOUT_SECONDS = 300
LOGIN_LOCKED_MESSAGE = (
    "Too many failed login attempts. Please wait a few minutes and try again."
)


def _login_attempt_key(request):
    ip_address = request.META.get("REMOTE_ADDR", "unknown")
    username = request.POST.get("username", "").strip().lower()[:150]
    return f"spsc:login-lock:{ip_address}:{username}"


class RateLimitedLoginView(LoginView):
    """Branded staff/member login with cache-based brute-force protection."""

    template_name = "accounts/login.html"
    authentication_form = SpscAuthenticationForm
    redirect_authenticated_user = True
    max_attempts = LOGIN_MAX_ATTEMPTS
    lockout_seconds = LOGIN_LOCKOUT_SECONDS

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["next"] = self.get_redirect_url() or ""
        return context

    def post(self, request, *args, **kwargs):
        self._lock_key = _login_attempt_key(request)
        if cache.get(self._lock_key, 0) >= self.max_attempts:
            form = self.get_form_class()(request=request)
            return self.render_to_response(
                self.get_context_data(form=form, login_locked=True)
            )
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        if not getattr(self, "_lock_key", None):
            self._lock_key = _login_attempt_key(self.request)
        attempts = cache.get(self._lock_key, 0) + 1
        cache.set(self._lock_key, attempts, self.lockout_seconds)
        return super().form_invalid(form)

    def form_valid(self, form):
        if getattr(self, "_lock_key", None):
            cache.delete(self._lock_key)
        return super().form_valid(form)

    def get_success_url(self):
        return self.get_redirect_url() or (
            reverse("core:management")
            if can_access_management(self.request.user)
            else reverse("core:junior")
        )
