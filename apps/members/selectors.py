"""Read helpers and role-scoped querysets for Member Management."""
from django.db.models import Q

from apps.accounts.models import Role

from .age import age_group_filter
from .models import (
    EmergencyContact,
    Guardian,
    GuardianConsent,
    Member,
    MemberAuditEvent,
    MemberDocument,
    MemberGuardian,
)


def member_directory(search="", status="", category="", age_group=""):
    """Basic directory queryset (never preloads private documents)."""
    queryset = Member.objects.select_related("user").all()
    search = (search or "").strip()
    if search:
        queryset = queryset.filter(
            Q(full_name__icontains=search)
            | Q(name_bn__icontains=search)
            | Q(membership_id__icontains=search)
        )
    if status in Member.Status.values:
        queryset = queryset.filter(status=status)
    if category in Member.MembershipCategory.values:
        queryset = queryset.filter(membership_category=category)
    lookup = age_group_filter(age_group)
    if lookup:
        queryset = queryset.filter(**lookup)
    return queryset


def member_for_user(user):
    """Return the Member profile linked to a login account, or None."""
    if not getattr(user, "is_authenticated", False):
        return None
    return Member.objects.filter(user=user).first()


def guardian_for_user(user):
    """Return the Guardian profile linked to a login account, or None."""
    if not getattr(user, "is_authenticated", False):
        return None
    return Guardian.objects.filter(user=user).first()


def junior_display_name(user):
    """Safe greeting name for the Junior shell (never another member's data)."""
    if not getattr(user, "is_authenticated", False):
        return ""
    if getattr(user, "role", None) == Role.MEMBER:
        member = Member.objects.filter(user=user).only("full_name").first()
        if member:
            return member.full_name
    elif getattr(user, "role", None) == Role.PARENT_GUARDIAN:
        guardian = Guardian.objects.filter(user=user).only("full_name").first()
        if guardian:
            return guardian.full_name
    return user.display_name


def children_for_guardian(guardian):
    """Only the children explicitly linked to this guardian."""
    if guardian is None:
        return Member.objects.none()
    return (
        Member.objects.filter(guardian_links__guardian=guardian)
        .distinct()
        .order_by("full_name", "pk")
    )


def child_for_guardian(guardian, pk):
    """Return a linked child or None (callers turn None into a 404)."""
    if guardian is None:
        return None
    return (
        Member.objects.filter(pk=pk, guardian_links__guardian=guardian)
        .distinct()
        .first()
    )


def guardian_links_for(member):
    return MemberGuardian.objects.filter(member=member).select_related(
        "guardian", "guardian__user", "created_by"
    )


def emergency_contacts_for(member):
    return EmergencyContact.objects.filter(member=member)


def current_consents_for(member):
    return (
        GuardianConsent.objects.filter(member=member, is_current=True)
        .select_related("guardian", "recorded_by")
        .order_by("scope")
    )


def current_consent_map(member):
    return {consent.scope: consent for consent in current_consents_for(member)}


def consent_history_for(member):
    return GuardianConsent.objects.filter(member=member).select_related(
        "guardian", "recorded_by"
    )


def documents_for(member):
    return MemberDocument.objects.filter(member=member).select_related(
        "uploaded_by", "verified_by"
    )


def audit_events_for(member):
    return MemberAuditEvent.objects.filter(member=member).select_related("actor")


def active_member_count():
    return Member.objects.filter(status=Member.Status.ACTIVE).count()
