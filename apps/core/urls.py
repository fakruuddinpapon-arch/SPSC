from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("health/", views.health, name="health"),
    path("language/", views.set_language, name="set_language"),
    path("junior/", views.junior_dashboard, name="junior"),
    path("junior/<slug:section>/", views.junior_section, name="junior_section"),
    path("management/", views.management_dashboard, name="management"),
    path("management/<slug:section>/", views.management_section, name="management_section"),
]
