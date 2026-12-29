"""Capability permissions inside the Members management module (Phase 4)."""
from apps.accounts.models import Role
from apps.accounts.permissions import can_access_section

VIEW_MEMBERS = "members.view"
VIEW_SENSITIVE = "members.view_sensitive"
VIEW_NOTES = "members.view_notes"
VIEW_GUARDIANS = "members.view_guardians"
MANAGE_MEMBERS = "members.manage"
CHANGE_STATUS = "members.change_status"
MANAGE_GUARDIANS = "members.manage_guardians"
MANAGE_CONSENTS = "members.manage_consents"
MANAGE_DOCUMENTS = "members.manage_documents"
VERIFY_DOCUMENTS = "members.verify_documents"
DELETE_DOCUMENTS = "members.delete_documents"
VIEW_AUDIT = "members.view_audit"

ALL_CAPABILITIES = frozenset(
    {
        VIEW_MEMBERS,
        VIEW_SENSITIVE,
        VIEW_NOTES,
        VIEW_GUARDIANS,
        MANAGE_MEMBERS,
        CHANGE_STATUS,
        MANAGE_GUARDIANS,
        MANAGE_CONSENTS,
        MANAGE_DOCUMENTS,
        VERIFY_DOCUMENTS,
        DELETE_DOCUMENTS,
        VIEW_AUDIT,
    }
)

ROLE_CAPABILITIES = {
    Role.SUPER_ADMIN: ALL_CAPABILITIES,
    Role.PRESIDENT: ALL_CAPABILITIES - {DELETE_DOCUMENTS},
    Role.GENERAL_SECRETARY: ALL_CAPABILITIES - {DELETE_DOCUMENTS},
    Role.SPORTS_SECRETARY: frozenset({VIEW_MEMBERS, VIEW_GUARDIANS}),
    Role.CULTURAL_SECRETARY: frozenset({VIEW_MEMBERS, VIEW_GUARDIANS}),
    Role.TREASURER: frozenset(),
    Role.COACH: frozenset(),
    Role.MEMBER: frozenset(),
    Role.PARENT_GUARDIAN: frozenset(),
}


def capabilities_for(user):
    """Return the set of Members capabilities for ``user``."""
    if not getattr(user, "is_authenticated", False):
        return frozenset()
    if getattr(user, "is_superuser", False):
        return ALL_CAPABILITIES
    if not can_access_section(user, "members"):
        return frozenset()
    return ROLE_CAPABILITIES.get(getattr(user, "role", None), frozenset())


def has_capability(user, capability):
    return capability in capabilities_for(user)
