"""Private document services: validated upload, verification and deletion."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from ..models import MemberAuditEvent, MemberDocument
from ..validators import validate_private_document
from .audit import record_audit


def upload_document(member, uploaded_file, document_type, label="", actor=None):
    if document_type not in MemberDocument.DocumentType.values:
        raise ValidationError({"document_type": "Unknown document type."})
    validate_private_document(uploaded_file)

    with transaction.atomic():
        document = MemberDocument(
            member=member,
            document_type=document_type,
            label=(label or "").strip()[:100],
            uploaded_by=actor if getattr(actor, "is_authenticated", False) else None,
        )
        document.file.save(uploaded_file.name, uploaded_file, save=False)
        document.save()
        record_audit(
            member,
            actor,
            MemberAuditEvent.Action.DOCUMENT_UPLOADED,
            {"document_type": document_type, "document_id": document.pk},
        )
    return document


def verify_document(document, actor=None, note=""):
    document.is_verified = True
    document.verified_by = actor if getattr(actor, "is_authenticated", False) else None
    document.verified_at = timezone.now()
    document.verification_note = (note or "").strip()[:255]
    document.save(
        update_fields=["is_verified", "verified_by", "verified_at", "verification_note"]
    )
    record_audit(
        document.member,
        actor,
        MemberAuditEvent.Action.DOCUMENT_VERIFIED,
        {"document_type": document.document_type, "document_id": document.pk},
    )
    return document


def delete_document(document, actor=None):
    member = document.member
    metadata = {"document_type": document.document_type, "document_id": document.pk}
    with transaction.atomic():
        document.delete()
        record_audit(
            member, actor, MemberAuditEvent.Action.DOCUMENT_DELETED, metadata
        )


def record_download(document, actor=None):
    return record_audit(
        document.member,
        actor,
        MemberAuditEvent.Action.DOCUMENT_DOWNLOADED,
        {"document_type": document.document_type, "document_id": document.pk},
    )
