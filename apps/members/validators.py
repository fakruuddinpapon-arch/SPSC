"""Shared validators for member, guardian, contact and private document data."""
import re
from pathlib import Path

from django.core.exceptions import ValidationError

from apps.core.i18n import translate

PHONE_RE = re.compile(r"^\+?[0-9\s\-]{7,20}$")
DIGIT_RE = re.compile(r"\d")

ALLOWED_DOCUMENT_EXTENSIONS = (".pdf", ".jpg", ".jpeg", ".png", ".webp")
MAX_DOCUMENT_SIZE_BYTES = 5 * 1024 * 1024
MAX_DOCUMENT_SIZE_LABEL = "5 MB"

_MAGIC_CHECKS = {
    ".pdf": lambda head: head.startswith(b"%PDF-"),
    ".png": lambda head: head.startswith(b"\x89PNG\r\n\x1a\n"),
    ".jpg": lambda head: head.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda head: head.startswith(b"\xff\xd8\xff"),
    ".webp": lambda head: head[:4] == b"RIFF" and head[8:12] == b"WEBP",
}

CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


def validate_phone(value):
    """Loose Bangladeshi/international phone check (7–20 digits)."""
    value = (value or "").strip()
    if not PHONE_RE.fullmatch(value) or len(DIGIT_RE.findall(value)) < 7:
        raise ValidationError(
            "Enter a valid phone number (7 to 20 digits; + and spaces allowed).",
            code="invalid_phone",
        )


def make_phone_validator(lang="en"):
    """Return a language-aware phone validator for forms."""

    def _validator(value):
        value = (value or "").strip()
        if not PHONE_RE.fullmatch(value) or len(DIGIT_RE.findall(value)) < 7:
            raise ValidationError(
                translate(lang, "members.error.invalid_phone"),
                code="invalid_phone",
            )

    return _validator


def document_extension(filename):
    return Path(str(filename or "")).suffix.lower()


def validate_document_extension(value):
    name = getattr(value, "name", value)
    if document_extension(name) not in ALLOWED_DOCUMENT_EXTENSIONS:
        raise ValidationError(
            "Only PDF, JPG, PNG or WEBP documents are allowed.",
            code="file_type_not_allowed",
        )


def validate_document_size(value):
    size = getattr(value, "size", None)
    if size is not None and size > MAX_DOCUMENT_SIZE_BYTES:
        raise ValidationError(
            f"Documents must be {MAX_DOCUMENT_SIZE_LABEL} or smaller.",
            code="file_too_large",
        )


def validate_document_magic(value):
    """Check the file's first bytes, not the browser's claimed content type."""
    ext = document_extension(getattr(value, "name", ""))
    checker = _MAGIC_CHECKS.get(ext)
    if checker is None:
        raise ValidationError("Unsupported document type.", code="file_type_not_allowed")
    try:
        value.seek(0)
        head = value.read(16)
        value.seek(0)
    except Exception as exc:  # pragma: no cover - defensive for unusual uploads
        raise ValidationError("The file could not be read.", code="file_unreadable") from exc
    if not isinstance(head, (bytes, bytearray)) or not checker(bytes(head)):
        raise ValidationError(
            "The file contents do not match its file type.",
            code="file_content_mismatch",
        )


def validate_private_document(value):
    """Full validation used by forms and the document service."""
    validate_document_extension(value)
    validate_document_size(value)
    validate_document_magic(value)


def content_type_for(filename):
    return CONTENT_TYPES.get(document_extension(filename), "application/octet-stream")
