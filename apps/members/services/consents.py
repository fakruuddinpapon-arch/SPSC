"""Guardian consent rules and append-only history."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from ..models import GuardianConsent, MemberAuditEvent, MemberGuardian
from .audit import record_audit

CONSENT_POLICY_VERSION = "v1"
CONSENT_SCOPES = tuple(GuardianConsent.Scope.values)
CONSENT_DECISIONS = tuple(GuardianConsent.Decision.values)
CONSENT_METHODS = tuple(GuardianConsent.Method.values)


def requires_guardian_consent(member):
    """Minors (under 18 on today's date) need guardian consent."""
    return bool(member and member.is_minor)


def has_current_consent(member, scope):
    """True only for a current GRANTED consent from a currently linked guardian."""
    return GuardianConsent.objects.filter(
        member=member,
        scope=scope,
        decision=GuardianConsent.Decision.GRANTED,
        is_current=True,
        guardian__member_links__member=member,
    ).exists()


def record_consent(
    member,
    guardian,
    scope,
    decision,
    method,
    recorded_by=None,
    policy_version=CONSENT_POLICY_VERSION,
    note="",
):
    """Record a new consent decision, superseding the previous current row."""
    if scope not in CONSENT_SCOPES:
        raise ValidationError({"scope": "Unknown consent scope."})
    if decision not in CONSENT_DECISIONS:
        raise ValidationError({"decision": "Unknown consent decision."})
    if method not in CONSENT_METHODS:
        raise ValidationError({"method": "Unknown consent method."})
    if not MemberGuardian.objects.filter(member=member, guardian=guardian).exists():
        raise ValidationError(
            {"guardian": "Consent can only be recorded from a linked guardian."}
        )
    policy_version = (policy_version or CONSENT_POLICY_VERSION).strip()[:20] or CONSENT_POLICY_VERSION

    with transaction.atomic():
        GuardianConsent.objects.filter(
            member=member, scope=scope, is_current=True
        ).update(is_current=False)
        consent = GuardianConsent.objects.create(
            member=member,
            guardian=guardian,
            scope=scope,
            decision=decision,
            policy_version=policy_version,
            method=method,
            recorded_by=recorded_by if getattr(recorded_by, "is_authenticated", False) else None,
            recorded_at=timezone.now(),
            note=(note or "").strip()[:255],
            is_current=True,
        )
        record_audit(
            member,
            recorded_by,
            MemberAuditEvent.Action.CONSENT_RECORDED,
            {"scope": scope, "decision": decision, "policy_version": policy_version},
        )
    return consent
