"""Guardian, guardian-link and emergency-contact services."""
from django.core.exceptions import ValidationError
from django.db import transaction

from ..models import EmergencyContact, Guardian, MemberAuditEvent, MemberGuardian
from .audit import record_audit

GUARDIAN_FIELDS = (
    "full_name",
    "name_bn",
    "phone",
    "alternate_phone",
    "email",
    "user",
)
EMERGENCY_FIELDS = (
    "name",
    "relationship",
    "phone",
    "alternate_phone",
    "is_primary",
)


def create_guardian(data):
    guardian = Guardian()
    for field in GUARDIAN_FIELDS:
        if field in data:
            setattr(guardian, field, data[field])
    guardian.full_clean()
    guardian.save()
    return guardian


def update_guardian(guardian, data, actor=None, member=None):
    # Read the persisted values fresh: ModelForm validation may already have
    # applied cleaned data to the instance before this service is called.
    stored = Guardian.objects.get(pk=guardian.pk) if guardian.pk else guardian
    old = {}
    for field in GUARDIAN_FIELDS:
        old[field] = (
            getattr(stored, f"{field}_id") if field == "user" else getattr(stored, field)
        )
    for field in GUARDIAN_FIELDS:
        if field in data:
            setattr(guardian, field, data[field])
    guardian.full_clean()
    changed = []
    for field in GUARDIAN_FIELDS:
        current = (
            getattr(guardian, f"{field}_id") if field == "user" else getattr(guardian, field)
        )
        if current != old[field]:
            changed.append(field)
    guardian.save()
    if member is not None and changed:
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.GUARDIAN_UPDATED,
            {"guardian_id": guardian.pk, "fields": changed},
        )
    return guardian


def link_guardian(
    member,
    guardian,
    relationship,
    is_primary=False,
    relationship_note="",
    actor=None,
):
    if relationship not in MemberGuardian.Relationship.values:
        raise ValidationError({"relationship": "Unknown relationship."})
    if MemberGuardian.objects.filter(member=member, guardian=guardian).exists():
        raise ValidationError({"guardian": "This guardian is already linked to the member."})

    with transaction.atomic():
        has_links = MemberGuardian.objects.filter(member=member).exists()
        make_primary = bool(is_primary or not has_links)
        if make_primary:
            MemberGuardian.objects.filter(member=member, is_primary=True).update(
                is_primary=False
            )
        link = MemberGuardian.objects.create(
            member=member,
            guardian=guardian,
            relationship=relationship,
            relationship_note=(relationship_note or "").strip()[:120],
            is_primary=make_primary,
            created_by=actor if getattr(actor, "is_authenticated", False) else None,
        )
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.GUARDIAN_LINKED,
            {
                "guardian_id": guardian.pk,
                "relationship": relationship,
                "is_primary": make_primary,
            },
        )
    return link


def update_guardian_link(link, relationship, relationship_note="", is_primary=False, actor=None):
    """Update a guardian link's relationship and primary flag."""
    if relationship not in MemberGuardian.Relationship.values:
        raise ValidationError({"relationship": "Unknown relationship."})
    member = link.member
    old_primary = link.is_primary
    old_relationship = link.relationship
    with transaction.atomic():
        if is_primary:
            MemberGuardian.objects.filter(member=member, is_primary=True).exclude(
                pk=link.pk
            ).update(is_primary=False)
            link.is_primary = True
        elif old_primary:
            replacement = (
                MemberGuardian.objects.filter(member=member, is_primary=False)
                .exclude(pk=link.pk)
                .order_by("pk")
                .first()
            )
            if replacement is not None:
                link.is_primary = False
                replacement.is_primary = True
                replacement.save(update_fields=["is_primary"])
        link.relationship = relationship
        link.relationship_note = (relationship_note or "").strip()[:120]
        link.save(
            update_fields=["relationship", "relationship_note", "is_primary"]
        )
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.GUARDIAN_UPDATED,
            {
                "guardian_id": link.guardian_id,
                "link_id": link.pk,
                "relationship_changed": old_relationship != relationship,
                "primary_changed": old_primary != link.is_primary,
            },
        )
    return link


def unlink_guardian(link, actor=None):
    member = link.member
    if (
        member.is_minor
        and member.status == member.Status.ACTIVE
        and member.guardian_links.count() <= 1
    ):
        raise ValidationError(
            "An active minor must keep at least one linked guardian."
        )
    guardian_id = link.guardian_id
    relationship = link.relationship
    link_id = link.pk
    with transaction.atomic():
        link.delete()
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.GUARDIAN_UNLINKED,
            {"guardian_id": guardian_id, "relationship": relationship, "link_id": link_id},
        )


def add_emergency_contact(member, data, actor=None):
    contact = EmergencyContact(member=member)
    for field in EMERGENCY_FIELDS:
        if field in data:
            setattr(contact, field, data[field])
    contact.full_clean()

    with transaction.atomic():
        has_contacts = EmergencyContact.objects.filter(member=member).exists()
        make_primary = bool(contact.is_primary or not has_contacts)
        if make_primary:
            EmergencyContact.objects.filter(member=member, is_primary=True).update(
                is_primary=False
            )
        contact.is_primary = make_primary
        contact.save()
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.EMERGENCY_CONTACT_ADDED,
            {"contact_id": contact.pk, "is_primary": make_primary},
        )
    return contact


def remove_emergency_contact(contact, actor=None):
    member = contact.member
    if (
        member.is_minor
        and member.status == member.Status.ACTIVE
        and member.emergency_contacts.count() <= 1
    ):
        raise ValidationError(
            "An active minor must keep at least one emergency contact."
        )
    contact_id = contact.pk
    was_primary = contact.is_primary
    with transaction.atomic():
        contact.delete()
        if was_primary:
            next_contact = member.emergency_contacts.order_by("pk").first()
            if next_contact is not None:
                next_contact.is_primary = True
                next_contact.save(update_fields=["is_primary", "updated_at"])
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.EMERGENCY_CONTACT_REMOVED,
            {"contact_id": contact_id, "was_primary": was_primary},
        )
