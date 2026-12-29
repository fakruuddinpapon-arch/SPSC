import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.accounts.models import Role
from apps.core.storage import private_storage

from .age import age_group_key, calculate_age, is_minor_dob, MINOR_AGE
from .validators import validate_document_extension, validate_phone


def member_document_upload_to(instance, filename):
    """Random private path: never trust or reuse the original filename."""
    from .validators import ALLOWED_DOCUMENT_EXTENSIONS, document_extension

    ext = document_extension(filename)
    if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
        ext = ".bin"
    return f"members/documents/{uuid.uuid4().hex}{ext}"


class Member(models.Model):
    class MembershipCategory(models.TextChoices):
        JUNIOR = "junior", "Junior"
        ADULT = "adult", "Adult"
        HONORARY = "honorary", "Honorary"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"
        INACTIVE = "inactive", "Inactive"

    class Gender(models.TextChoices):
        FEMALE = "female", "Female"
        MALE = "male", "Male"
        OTHER = "other", "Other"
        PREFER_NOT_TO_SAY = "prefer_not_to_say", "Prefer not to say"

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A−"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B−"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB−"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O−"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="member_profile",
    )
    membership_id = models.CharField(max_length=24, unique=True, blank=True, editable=False)
    full_name = models.CharField(max_length=150)
    name_bn = models.CharField(max_length=150, blank=True)
    date_of_birth = models.DateField()
    membership_category = models.CharField(
        max_length=16,
        choices=MembershipCategory.choices,
        default=MembershipCategory.JUNIOR,
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    joined_on = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    address = models.CharField(max_length=255, blank=True)
    gender = models.CharField(max_length=20, choices=Gender.choices, blank=True)
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices, blank=True)
    internal_notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="members_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name", "pk"]

    def __str__(self):
        return f"{self.full_name} ({self.membership_id or 'new'})"

    def clean(self):
        errors = {}
        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            errors["date_of_birth"] = "Date of birth cannot be in the future."
        if (
            self.date_of_birth
            and self.membership_category == self.MembershipCategory.ADULT
            and calculate_age(self.date_of_birth) < MINOR_AGE
        ):
            errors["membership_category"] = "Adult members must be 18 years or older."
        if self.user_id and self.user.role != Role.MEMBER:
            errors["user"] = "Only accounts with the Member role can be linked to a member profile."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.membership_id:
            year = (self.joined_on or timezone.localdate()).year
            self.membership_id = f"SPSC-{year}-{self.pk:05d}"
            super().save(update_fields=["membership_id"])

    @property
    def age(self):
        return calculate_age(self.date_of_birth)

    @property
    def is_minor(self):
        return is_minor_dob(self.date_of_birth)

    @property
    def age_group(self):
        """Age-group key: child, teen, youth or adult."""
        return age_group_key(self.date_of_birth)


class Guardian(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="guardian_profile",
    )
    full_name = models.CharField(max_length=150)
    name_bn = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, validators=[validate_phone])
    alternate_phone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name", "pk"]

    def __str__(self):
        return self.full_name

    def clean(self):
        if self.user_id and self.user.role != Role.PARENT_GUARDIAN:
            raise ValidationError(
                {"user": "Only accounts with the Parent / Guardian role can be linked to a guardian."}
            )


class MemberGuardian(models.Model):
    class Relationship(models.TextChoices):
        FATHER = "father", "Father"
        MOTHER = "mother", "Mother"
        LEGAL_GUARDIAN = "legal_guardian", "Legal guardian"
        OTHER = "other", "Other"

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="guardian_links")
    guardian = models.ForeignKey(Guardian, on_delete=models.PROTECT, related_name="member_links")
    relationship = models.CharField(max_length=20, choices=Relationship.choices)
    relationship_note = models.CharField(max_length=120, blank=True)
    is_primary = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="guardian_links_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_primary", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["member", "guardian"], name="uniq_member_guardian_pair"
            ),
            models.UniqueConstraint(
                fields=["member"],
                condition=Q(is_primary=True),
                name="uniq_primary_guardian_per_member",
            ),
        ]

    def __str__(self):
        return f"{self.guardian.full_name} → {self.member.full_name}"


class GuardianConsent(models.Model):
    class Scope(models.TextChoices):
        MEMBERSHIP = "membership", "Membership administration"
        GENERAL_ACTIVITIES = "general_activities", "Regular club activities"
        EMERGENCY_MEDICAL = "emergency_medical", "Emergency medical care"
        INTERNAL_PHOTO = "internal_photo", "Internal photos and records"
        PUBLIC_MEDIA = "public_media", "Public website and social media"

    class Decision(models.TextChoices):
        GRANTED = "granted", "Granted"
        DECLINED = "declined", "Declined"
        WITHDRAWN = "withdrawn", "Withdrawn"

    class Method(models.TextChoices):
        PAPER_FORM = "paper_form", "Signed paper form"
        IN_PERSON = "in_person", "Recorded in person"
        GUARDIAN_PORTAL = "guardian_portal", "Guardian portal"
        OTHER = "other", "Other"

    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="consents")
    guardian = models.ForeignKey(Guardian, on_delete=models.PROTECT, related_name="consents")
    scope = models.CharField(max_length=32, choices=Scope.choices)
    decision = models.CharField(max_length=16, choices=Decision.choices)
    policy_version = models.CharField(max_length=20, default="v1")
    method = models.CharField(max_length=20, choices=Method.choices)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="consents_recorded",
    )
    recorded_at = models.DateTimeField(default=timezone.now)
    note = models.CharField(max_length=255, blank=True)
    is_current = models.BooleanField(default=True)

    class Meta:
        ordering = ["-recorded_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["member", "scope"],
                condition=Q(is_current=True),
                name="uniq_current_consent_per_member_scope",
            ),
        ]
        indexes = [
            models.Index(fields=["member", "scope", "-recorded_at"]),
        ]

    def __str__(self):
        return f"{self.member.full_name}: {self.scope} ({self.decision})"


class EmergencyContact(models.Model):
    member = models.ForeignKey(
        Member, on_delete=models.CASCADE, related_name="emergency_contacts"
    )
    name = models.CharField(max_length=150)
    relationship = models.CharField(max_length=60)
    phone = models.CharField(max_length=20, validators=[validate_phone])
    alternate_phone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_primary", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["member"],
                condition=Q(is_primary=True),
                name="uniq_primary_emergency_contact_per_member",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.relationship})"


class MemberDocument(models.Model):
    class DocumentType(models.TextChoices):
        BIRTH_REGISTRATION = "birth_registration", "Birth registration"
        IDENTITY_VERIFICATION = "identity_verification", "Identity verification"
        MEMBERSHIP_APPLICATION = "membership_application", "Membership application"
        GUARDIAN_CONSENT = "guardian_consent", "Guardian consent"
        PHOTOGRAPH = "photograph", "Profile photograph"
        OTHER = "other", "Other approved document"

    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="documents")
    document_type = models.CharField(max_length=32, choices=DocumentType.choices)
    label = models.CharField(max_length=100, blank=True)
    file = models.FileField(
        storage=private_storage,
        upload_to=member_document_upload_to,
        max_length=255,
        validators=[validate_document_extension],
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="documents_uploaded",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="documents_verified",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-uploaded_at", "-pk"]

    def __str__(self):
        return f"{self.get_document_type_display()} for {self.member.full_name}"

    def delete(self, *args, **kwargs):
        """Remove the physical private file together with the database row."""
        file_name = self.file.name if self.file else ""
        storage = self.file.storage if self.file else None
        result = super().delete(*args, **kwargs)
        if file_name and storage is not None:
            try:
                storage.delete(file_name)
            except OSError:  # pragma: no cover - missing file is not fatal
                pass
        return result


class MemberAuditEvent(models.Model):
    class Action(models.TextChoices):
        CREATED = "created", "Member created"
        PROFILE_UPDATED = "profile_updated", "Profile updated"
        STATUS_CHANGED = "status_changed", "Status changed"
        GUARDIAN_LINKED = "guardian_linked", "Guardian linked"
        GUARDIAN_UPDATED = "guardian_updated", "Guardian updated"
        GUARDIAN_UNLINKED = "guardian_unlinked", "Guardian unlinked"
        EMERGENCY_CONTACT_ADDED = "emergency_contact_added", "Emergency contact added"
        EMERGENCY_CONTACT_REMOVED = "emergency_contact_removed", "Emergency contact removed"
        CONSENT_RECORDED = "consent_recorded", "Consent recorded"
        DOCUMENT_UPLOADED = "document_uploaded", "Document uploaded"
        DOCUMENT_DOWNLOADED = "document_downloaded", "Document downloaded"
        DOCUMENT_VERIFIED = "document_verified", "Document verified"
        DOCUMENT_DELETED = "document_deleted", "Document deleted"

    member = models.ForeignKey(
        Member,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_events",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="member_audit_events",
    )
    action = models.CharField(max_length=40, choices=Action.choices)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.action} — {self.member_id or 'deleted member'}"
