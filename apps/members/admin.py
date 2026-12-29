"""Superuser-only, read-only Django admin registration for Member Management.

All sensitive writes go through services and the role-checked views. The admin
is an emergency inspection surface only: nobody can add, change or delete
member records here, and the raw private file field is never rendered.
"""
from django.contrib import admin

from .models import (
    EmergencyContact,
    Guardian,
    GuardianConsent,
    Member,
    MemberAuditEvent,
    MemberDocument,
    MemberGuardian,
)


class ReadOnlySuperuserAdmin(admin.ModelAdmin):
    """View-only admin visible only to active superusers."""

    actions = None

    def _is_superuser(self, request):
        return bool(
            getattr(request, "user", None)
            and request.user.is_active
            and request.user.is_superuser
        )

    def has_module_permission(self, request):
        return self._is_superuser(request)

    def has_view_permission(self, request, obj=None):
        return self._is_superuser(request)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Member)
class MemberAdmin(ReadOnlySuperuserAdmin):
    list_display = ("membership_id", "full_name", "membership_category", "status", "joined_on")
    list_filter = ("status", "membership_category")
    search_fields = ("membership_id", "full_name", "name_bn")
    readonly_fields = (
        "membership_id",
        "full_name",
        "name_bn",
        "date_of_birth",
        "membership_category",
        "status",
        "joined_on",
        "phone",
        "address",
        "gender",
        "blood_group",
        "internal_notes",
        "user",
        "created_by",
        "created_at",
        "updated_at",
    )
    fields = readonly_fields
    list_select_related = ("user",)


@admin.register(Guardian)
class GuardianAdmin(ReadOnlySuperuserAdmin):
    list_display = ("full_name", "phone", "email", "user")
    search_fields = ("full_name", "name_bn", "phone")
    readonly_fields = (
        "full_name",
        "name_bn",
        "phone",
        "alternate_phone",
        "email",
        "user",
        "created_at",
        "updated_at",
    )
    fields = readonly_fields


@admin.register(MemberGuardian)
class MemberGuardianAdmin(ReadOnlySuperuserAdmin):
    list_display = ("member", "guardian", "relationship", "is_primary")
    list_filter = ("relationship", "is_primary")
    readonly_fields = (
        "member",
        "guardian",
        "relationship",
        "relationship_note",
        "is_primary",
        "created_by",
        "created_at",
    )
    fields = readonly_fields


@admin.register(GuardianConsent)
class GuardianConsentAdmin(ReadOnlySuperuserAdmin):
    list_display = ("member", "scope", "decision", "guardian", "recorded_at", "is_current")
    list_filter = ("scope", "decision", "is_current")
    readonly_fields = (
        "member",
        "guardian",
        "scope",
        "decision",
        "policy_version",
        "method",
        "recorded_by",
        "recorded_at",
        "note",
        "is_current",
    )
    fields = readonly_fields


@admin.register(EmergencyContact)
class EmergencyContactAdmin(ReadOnlySuperuserAdmin):
    list_display = ("member", "name", "relationship", "phone", "is_primary")
    readonly_fields = (
        "member",
        "name",
        "relationship",
        "phone",
        "alternate_phone",
        "is_primary",
        "created_at",
        "updated_at",
    )
    fields = readonly_fields


@admin.register(MemberDocument)
class MemberDocumentAdmin(ReadOnlySuperuserAdmin):
    list_display = ("member", "document_type", "label", "uploaded_by", "uploaded_at", "is_verified")
    list_filter = ("document_type", "is_verified")
    # Never expose a file URL or upload widget: private files are only served
    # through the permission-checked download view.
    exclude = ("file",)
    readonly_fields = (
        "member",
        "document_type",
        "label",
        "file_reference",
        "uploaded_by",
        "uploaded_at",
        "is_verified",
        "verified_by",
        "verified_at",
        "verification_note",
    )

    @admin.display(description="Private file reference")
    def file_reference(self, obj):
        return obj.file.name if obj.file else "—"


@admin.register(MemberAuditEvent)
class MemberAuditEventAdmin(ReadOnlySuperuserAdmin):
    list_display = ("created_at", "member", "action", "actor")
    list_filter = ("action",)
    readonly_fields = ("member", "actor", "action", "metadata", "created_at")
    fields = readonly_fields
