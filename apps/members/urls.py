from django.urls import path

from . import views, views_junior

app_name = "members"

urlpatterns = [
    path("management/members/", views.member_list, name="list"),
    path("management/members/new/", views.member_create, name="create"),
    path("management/members/<int:pk>/", views.member_detail, name="detail"),
    path("management/members/<int:pk>/edit/", views.member_edit, name="edit"),
    path("management/members/<int:pk>/status/", views.member_status, name="status"),
    path(
        "management/members/<int:pk>/guardians/add/",
        views.guardian_add,
        name="guardian_add",
    ),
    path(
        "management/members/<int:pk>/guardians/<int:link_id>/edit/",
        views.guardian_edit,
        name="guardian_edit",
    ),
    path(
        "management/members/<int:pk>/guardians/<int:link_id>/unlink/",
        views.guardian_unlink,
        name="guardian_unlink",
    ),
    path(
        "management/members/<int:pk>/emergency-contacts/add/",
        views.emergency_add,
        name="emergency_add",
    ),
    path(
        "management/members/<int:pk>/emergency-contacts/<int:contact_id>/remove/",
        views.emergency_remove,
        name="emergency_remove",
    ),
    path(
        "management/members/<int:pk>/consents/record/",
        views.consent_add,
        name="consent_add",
    ),
    path(
        "management/members/<int:pk>/documents/upload/",
        views.document_upload,
        name="document_upload",
    ),
    path(
        "management/members/<int:pk>/documents/<int:doc_id>/download/",
        views.document_download,
        name="document_download",
    ),
    path(
        "management/members/<int:pk>/documents/<int:doc_id>/verify/",
        views.document_verify,
        name="document_verify",
    ),
    path(
        "management/members/<int:pk>/documents/<int:doc_id>/delete/",
        views.document_delete,
        name="document_delete",
    ),
    path("management/members/<int:pk>/audit/", views.member_audit, name="audit"),
    # SPSC Junior profile routes (same namespace so templates use members:*).
    path("junior/profile/", views_junior.junior_profile, name="junior_profile"),
    path(
        "junior/children/<int:pk>/",
        views_junior.junior_child_detail,
        name="junior_child_detail",
    ),
]
