from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import RateLimitedLoginView

app_name = "accounts"

urlpatterns = [
    path("login/", RateLimitedLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
