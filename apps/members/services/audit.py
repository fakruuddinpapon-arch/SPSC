"""Append-only audit trail helper for Member Management.

Metadata must only contain non-sensitive references (IDs, field names, status
keys, consent scope/decision). Never store phone numbers, dates of birth,
addresses, free-text notes or original filenames here.
"""
from ..models import MemberAuditEvent


def record_audit(member, actor, action, metadata=None):
    actor = actor if getattr(actor, "is_authenticated", False) else None
    return MemberAuditEvent.objects.create(
        member=member,
        actor=actor,
        action=action,
        metadata=metadata or {},
    )
