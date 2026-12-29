"""Member profile and membership status lifecycle services."""
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.accounts.models import Role

from ..models import Member, MemberAuditEvent, MemberGuardian
from .audit import record_audit
from .consents import has_current_consent

MEMBER_EDITABLE_FIELDS = (
    "full_name",
    "name_bn",
    "date_of_birth",
    "membership_category",
    "joined_on",
    "phone",
    "address",
    "gender",
    "blood_group",
    "internal_notes",
    "user",
)

ALLOWED_TRANSITIONS = {
    Member.Status.PENDING: frozenset({Member.Status.ACTIVE}),
    Member.Status.ACTIVE: frozenset({Member.Status.SUSPENDED, Member.Status.INACTIVE}),
    Member.Status.SUSPENDED: frozenset({Member.Status.ACTIVE, Member.Status.INACTIVE}),
    Member.Status.INACTIVE: frozenset({Member.Status.ACTIVE}),
}

ACTIVATION_BLOCKER_KEYS = (
    "members.status.blocker.joined_on",
    "members.status.blocker.guardian",
    "members.status.blocker.consent",
    "members.status.blocker.emergency",
    "members.status.blocker.adult_age",
)


def allowed_next_statuses(member):
    """Ordered list of status values the member may transition to."""
    allowed = ALLOWED_TRANSITIONS.get(member.status, frozenset())
    return [value for value in Member.Status.values if value in allowed]


def activation_blockers(member):
    """Return i18n keys for every unmet activation requirement."""
    blockers = []
    if not member.joined_on:
        blockers.append("members.status.blocker.joined_on")
    if member.is_minor:
        if not MemberGuardian.objects.filter(member=member).exists():
            blockers.append("members.status.blocker.guardian")
        if not has_current_consent(member, "membership"):
            blockers.append("members.status.blocker.consent")
        if not member.emergency_contacts.exists():
            blockers.append("members.status.blocker.emergency")
    elif (
        member.membership_category == Member.MembershipCategory.ADULT
        and member.age is not None
        and member.age < 18
    ):
        blockers.append("members.status.blocker.adult_age")
    return blockers


def create_member(data, actor=None):
    member = Member()
    for field in MEMBER_EDITABLE_FIELDS:
        if field in data:
            setattr(member, field, data[field])
    member.created_by = actor if getattr(actor, "is_authenticated", False) else None
    member.status = Member.Status.PENDING
    member.full_clean()
    member.save()
    record_audit(
        member,
        actor,
        MemberAuditEvent.Action.CREATED,
        {"status": member.status, "category": member.membership_category},
    )
    return member


def update_member(member, data, actor=None):
    # Compare against persisted values: ModelForm validation may already have
    # applied cleaned data to ``member`` before this service runs.
    stored = Member.objects.get(pk=member.pk)
    old = {}
    for field in MEMBER_EDITABLE_FIELDS:
        old[field] = (
            getattr(stored, f"{field}_id") if field == "user" else getattr(stored, field)
        )
    for field in MEMBER_EDITABLE_FIELDS:
        if field in data:
            setattr(member, field, data[field])
    member.full_clean()
    if member.status == Member.Status.ACTIVE:
        blockers = activation_blockers(member)
        if blockers:
            raise ValidationError(
                {"__all__": ["These changes would leave an active member without required safeguards."]}
            )
    changed = []
    for field in MEMBER_EDITABLE_FIELDS:
        current = (
            getattr(member, f"{field}_id") if field == "user" else getattr(member, field)
        )
        if current != old[field]:
            changed.append(field)
    member.save()
    if changed:
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.PROFILE_UPDATED,
            {"fields": changed},
        )
    return member


def change_status(member, new_status, actor=None, joined_on=None, reason=""):
    if new_status not in Member.Status.values:
        raise ValidationError({"new_status": "Unknown membership status."})
    if new_status not in ALLOWED_TRANSITIONS.get(member.status, frozenset()):
        raise ValidationError(
            {"new_status": "This membership status change is not allowed."}
        )
    with transaction.atomic():
        previous = member.status
        if joined_on is not None and not member.joined_on:
            member.joined_on = joined_on
        if new_status == Member.Status.ACTIVE:
            blockers = activation_blockers(member)
            if blockers:
                raise ValidationError(
                    {"new_status": "Activation requirements are not complete."}
                )
        member.status = new_status
        member.save()
        metadata = {"from": previous, "to": new_status}
        reason = (reason or "").strip()
        if reason:
            metadata["reason"] = reason[:200]
        record_audit(member, actor, MemberAuditEvent.Action.STATUS_CHANGED, metadata)
    return member


def linkable_member_accounts(member=None):
    """Member-role logins that are not yet linked to another member profile."""
    from django.contrib.auth import get_user_model

    queryset = get_user_model().objects.filter(role=Role.MEMBER)
    if member is not None and member.user_id:
        queryset = queryset.filter(pk=member.user_id)
    else:
        queryset = queryset.filter(member_profile__isnull=True)
    return queryset.order_by("username")


def linkable_guardian_accounts(guardian=None):
    """Parent/Guardian-role logins not yet linked to another guardian."""
    from django.contrib.auth import get_user_model

    queryset = get_user_model().objects.filter(role=Role.PARENT_GUARDIAN)
    if guardian is not None and guardian.user_id:
        queryset = queryset.filter(pk=guardian.user_id)
    else:
        queryset = queryset.filter(guardian_profile__isnull=True)
    return queryset.order_by("username")
