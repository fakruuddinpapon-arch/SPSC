"""Root URL configuration for SPSC ICMS."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    # Members routes are included before core so /management/members/ and
    # /junior/profile/ resolve to the live Phase 4 views.
    path("", include("apps.members.urls")),
    path("", include("apps.core.urls")),
]
