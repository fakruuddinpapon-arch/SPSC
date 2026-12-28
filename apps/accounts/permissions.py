"""Role-based, least-privilege section permissions for the management shell.

Only these access rules are enforced in Phase 3. They live in one place so the
club can refine them after formal approval of its user permission matrix.
"""
from .models import Role

ALL_MANAGEMENT_SECTIONS = frozenset(
    {
        "dashboard",
        "members",
        "sports",
        "cultural",
        "community",
        "events",
        "attendance",
        "finance",
        "reports",
        "settings",
    }
)

ROLE_SECTION_ACCESS = {
    Role.SUPER_ADMIN: ALL_MANAGEMENT_SECTIONS,
    Role.PRESIDENT: ALL_MANAGEMENT_SECTIONS - {"settings"},
    Role.GENERAL_SECRETARY: frozenset(
        {"dashboard", "members", "community", "events", "attendance", "reports"}
    ),
    Role.TREASURER: frozenset({"dashboard", "finance", "reports"}),
    Role.SPORTS_SECRETARY: frozenset(
        {"dashboard", "members", "sports", "events", "attendance", "reports"}
    ),
    Role.CULTURAL_SECRETARY: frozenset(
        {"dashboard", "members", "cultural", "community", "events", "attendance", "reports"}
    ),
    Role.COACH: frozenset({"dashboard", "sports", "attendance"}),
    Role.MEMBER: frozenset(),
    Role.PARENT_GUARDIAN: frozenset(),
}


def accessible_sections(user):
    """Return the set of management sections this user may open."""
    if not getattr(user, "is_authenticated", False):
        return frozenset()
    if getattr(user, "is_superuser", False):
        return ALL_MANAGEMENT_SECTIONS
    return ROLE_SECTION_ACCESS.get(getattr(user, "role", None), frozenset())


def can_access_management(user):
    return "dashboard" in accessible_sections(user)


def can_access_section(user, section):
    return section in accessible_sections(user)
