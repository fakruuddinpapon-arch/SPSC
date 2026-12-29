"""Bilingual forms and validation for Member Management."""
from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import Role
from apps.core.i18n import choice_label, translate, translated_choices

from .age import calculate_age, MINOR_AGE
from .models import (
    EmergencyContact,
    Guardian,
    GuardianConsent,
    Member,
    MemberDocument,
    MemberGuardian,
)
from .services.consents import CONSENT_POLICY_VERSION
from .services.guardians import link_guardian, update_guardian, update_guardian_link
from .services.members import (
    allowed_next_statuses,
    linkable_guardian_accounts,
    linkable_member_accounts,
)
from .validators import (
    make_phone_validator,
    validate_private_document,
)


class BilingualFormMixin:
    """Apply translated labels/help/placeholders and SPSC form classes."""

    lang = "en"
    label_keys = {}
    help_keys = {}
    placeholder_keys = {}
    choice_groups = {}

    def __init__(self, *args, lang=None, **kwargs):
        if lang is not None:
            self.lang = lang
        super().__init__(*args, **kwargs)
        self._apply_language()

    def tr(self, key, **params):
        return translate(self.lang, key, default=key, **params)

    def _apply_language(self):
        for name, key in self.label_keys.items():
            if name in self.fields:
                self.fields[name].label = self.tr(key)
        for name, key in self.help_keys.items():
            if name in self.fields:
                self.fields[name].help_text = self.tr(key)
        for name, key in self.placeholder_keys.items():
            if name in self.fields:
                self.fields[name].widget.attrs["placeholder"] = self.tr(key)
        for name, group in self.choice_groups.items():
            field = self.fields.get(name)
            if field is None:
                continue
            choices = list(field.choices)
            rebuilt = []
            for value, label in choices:
                if value in ("", None):
                    rebuilt.append((value, label))
                else:
                    rebuilt.append(
                        (value, choice_label(self.lang, group, value, str(label)))
                    )
            field.choices = rebuilt
        for field in self.fields.values():
            existing = field.widget.attrs.get("class", "")
            if isinstance(field.widget, forms.CheckboxInput):
                css = "form-check"
            elif isinstance(field.widget, forms.Textarea):
                css = "form-input form-input--textarea"
            else:
                css = "form-input"
            if css not in existing:
                field.widget.attrs["class"] = f"{existing} {css}".strip()

    def set_required_message(self, name, key="members.error.required"):
        if name in self.fields:
            self.fields[name].error_messages["required"] = self.tr(key)


class MemberForm(BilingualFormMixin, forms.ModelForm):
    label_keys = {
        "full_name": "members.form.full_name",
        "name_bn": "members.form.name_bn",
        "date_of_birth": "members.form.date_of_birth",
        "membership_category": "members.form.membership_category",
        "joined_on": "members.form.joined_on",
        "phone": "members.form.phone",
        "address": "members.form.address",
        "gender": "members.form.gender",
        "blood_group": "members.form.blood_group",
        "internal_notes": "members.form.internal_notes",
        "user": "members.form.user",
    }
    help_keys = {
        "name_bn": "members.form.name_bn_help",
        "date_of_birth": "members.form.date_of_birth_help",
        "joined_on": "members.form.joined_on_help",
        "phone": "members.form.phone_help",
        "internal_notes": "members.form.internal_notes_help",
        "user": "members.form.user_help",
    }
    placeholder_keys = {
        "full_name": "members.form.full_name_ph",
        "name_bn": "members.form.name_bn_ph",
        "phone": "members.form.phone_ph",
        "address": "members.form.address_ph",
    }
    choice_groups = {
        "membership_category": "membership_category",
        "gender": "gender",
        "blood_group": "blood_group",
    }

    class Meta:
        model = Member
        fields = [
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
        ]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "joined_on": forms.DateInput(attrs={"type": "date"}),
            "address": forms.TextInput(),
            "internal_notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        member = self.instance if getattr(self.instance, "pk", None) else None
        self.fields["user"].queryset = linkable_member_accounts(member)
        self.fields["user"].required = False
        self.fields["phone"].validators = [make_phone_validator(self.lang)]
        self.fields["gender"].choices = [("", self.tr("common.not_specified"))] + list(
            translated_choices(self.lang, "gender", Member.Gender.choices)
        )
        self.fields["blood_group"].choices = [("", self.tr("common.not_specified"))] + list(
            translated_choices(self.lang, "blood_group", Member.BloodGroup.choices)
        )
        self.fields["membership_category"].choices = translated_choices(
            self.lang, "membership_category", Member.MembershipCategory.choices
        )
        self.set_required_message("full_name")
        self.set_required_message("date_of_birth")
        self.set_required_message("membership_category")
        for name in ("date_of_birth", "joined_on"):
            self.fields[name].widget.attrs.setdefault("class", "form-input")

    def clean_date_of_birth(self):
        date_of_birth = self.cleaned_data.get("date_of_birth")
        if date_of_birth and date_of_birth > timezone.localdate():
            raise ValidationError(self.tr("members.error.dob_future"))
        return date_of_birth

    def clean_joined_on(self):
        joined_on = self.cleaned_data.get("joined_on")
        if joined_on and joined_on > timezone.localdate():
            raise ValidationError(self.tr("members.error.joined_future"))
        return joined_on

    def clean(self):
        cleaned = super().clean()
        dob = cleaned.get("date_of_birth")
        category = cleaned.get("membership_category")
        if (
            dob
            and category == Member.MembershipCategory.ADULT
            and calculate_age(dob) < MINOR_AGE
        ):
            self.add_error(
                "membership_category", self.tr("members.error.adult_age")
            )
        user = cleaned.get("user")
        if user is not None and user.role != Role.MEMBER:
            self.add_error("user", self.tr("members.error.user_role"))
        return cleaned


class MemberStatusForm(BilingualFormMixin, forms.Form):
    new_status = forms.ChoiceField()
    joined_on = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    reason = forms.CharField(
        required=False, widget=forms.Textarea(attrs={"rows": 2}), max_length=200
    )
    label_keys = {
        "new_status": "members.status.new_status",
        "joined_on": "members.form.joined_on",
        "reason": "members.status.reason",
    }
    help_keys = {
        "joined_on": "members.status.joined_on_help",
        "reason": "members.status.reason_help",
    }
    choice_groups = {"new_status": "status"}

    def __init__(self, *args, member=None, **kwargs):
        self.member = member
        super().__init__(*args, **kwargs)
        allowed = allowed_next_statuses(member)
        self.allowed_statuses = allowed
        self.fields["new_status"].choices = [("", self.tr("members.status.choose"))] + [
            (value, choice_label(self.lang, "status", value)) for value in allowed
        ]
        self.fields["joined_on"].required = not bool(member.joined_on)
        if member.joined_on and not self.is_bound:
            self.fields["joined_on"].initial = member.joined_on
        self.set_required_message("new_status", "members.status.choose")
        self.set_required_message("joined_on")
        self.fields["joined_on"].widget.attrs["class"] = "form-input"
        # Allow empty when the member already has a joining date.
        if member.joined_on:
            self.fields["joined_on"].required = False

    def clean_joined_on(self):
        joined_on = self.cleaned_data.get("joined_on")
        if joined_on and joined_on > timezone.localdate():
            raise ValidationError(self.tr("members.error.joined_future"))
        return joined_on

    def clean_new_status(self):
        value = self.cleaned_data.get("new_status")
        if value and value not in self.allowed_statuses:
            raise ValidationError(self.tr("members.status.error_transition"))
        return value

    def clean(self):
        cleaned = super().clean()
        new_status = cleaned.get("new_status")
        if (
            new_status == Member.Status.ACTIVE
            and not self.member.joined_on
            and not cleaned.get("joined_on")
        ):
            self.add_error("joined_on", self.tr("members.status.blocker.joined_on"))
        return cleaned


class GuardianLinkForm(BilingualFormMixin, forms.Form):
    guardian = forms.ModelChoiceField(queryset=Guardian.objects.none(), required=False)
    full_name = forms.CharField(max_length=150, required=False)
    name_bn = forms.CharField(max_length=150, required=False)
    phone = forms.CharField(max_length=20, required=False)
    alternate_phone = forms.CharField(max_length=20, required=False)
    email = forms.EmailField(required=False)
    guardian_user = forms.ModelChoiceField(
        queryset=get_user_model().objects.none(), required=False
    )
    relationship = forms.ChoiceField(choices=MemberGuardian.Relationship.choices)
    relationship_note = forms.CharField(max_length=120, required=False)
    is_primary = forms.BooleanField(required=False)

    label_keys = {
        "guardian": "members.guardian.existing",
        "full_name": "members.guardian.full_name",
        "name_bn": "members.guardian.name_bn",
        "phone": "members.guardian.phone",
        "alternate_phone": "members.guardian.alternate_phone",
        "email": "members.guardian.email",
        "guardian_user": "members.guardian.login_account",
        "relationship": "members.guardian.relationship",
        "relationship_note": "members.guardian.relationship_note",
        "is_primary": "members.guardian.is_primary",
    }
    help_keys = {
        "guardian": "members.guardian.existing_help",
        "guardian_user": "members.guardian.login_account_help",
        "relationship_note": "members.guardian.relationship_note_help",
        "is_primary": "members.guardian.is_primary_help",
    }
    placeholder_keys = {
        "full_name": "members.form.full_name_ph",
        "phone": "members.form.phone_ph",
    }
    choice_groups = {"relationship": "relationship"}

    def __init__(self, *args, member=None, **kwargs):
        self.member = member
        super().__init__(*args, **kwargs)
        linked_ids = list(
            MemberGuardian.objects.filter(member=member).values_list(
                "guardian_id", flat=True
            )
        )
        self.fields["guardian"].queryset = (
            Guardian.objects.exclude(pk__in=linked_ids).order_by("full_name", "pk")
        )
        self.fields["guardian"].empty_label = self.tr("members.guardian.choose_existing")
        self.fields["guardian_user"].queryset = linkable_guardian_accounts(None)
        self.fields["guardian_user"].empty_label = self.tr("common.not_linked")
        self.fields["phone"].validators = [make_phone_validator(self.lang)]
        self.fields["alternate_phone"].validators = [make_phone_validator(self.lang)]
        self.fields["relationship"].choices = [("", self.tr("common.choose"))] + list(
            translated_choices(self.lang, "relationship", MemberGuardian.Relationship.choices)
        )
        self.set_required_message("relationship")

    def clean(self):
        cleaned = super().clean()
        existing = cleaned.get("guardian")
        new_values_present = any(
            [
                cleaned.get("full_name"),
                cleaned.get("name_bn"),
                cleaned.get("phone"),
                cleaned.get("alternate_phone"),
                cleaned.get("email"),
                cleaned.get("guardian_user"),
            ]
        )
        if existing and new_values_present:
            raise ValidationError(self.tr("members.guardian.error_choose_one"))
        if not existing:
            if not cleaned.get("full_name"):
                self.add_error("full_name", self.tr("members.guardian.error_new_name"))
            if not cleaned.get("phone"):
                self.add_error("phone", self.tr("members.guardian.error_new_phone"))
        relationship = cleaned.get("relationship")
        if (
            relationship == MemberGuardian.Relationship.OTHER
            and not (cleaned.get("relationship_note") or "").strip()
        ):
            self.add_error(
                "relationship_note", self.tr("members.guardian.error_note_required")
            )
        return cleaned

    def save(self, actor=None):
        cd = self.cleaned_data
        guardian = cd.get("guardian")
        if guardian is None:
            from .services.guardians import create_guardian

            guardian = create_guardian(
                {
                    "full_name": cd["full_name"],
                    "name_bn": cd.get("name_bn", ""),
                    "phone": cd["phone"],
                    "alternate_phone": cd.get("alternate_phone", ""),
                    "email": cd.get("email", ""),
                    "user": cd.get("guardian_user"),
                }
            )
        return link_guardian(
            self.member,
            guardian,
            cd["relationship"],
            is_primary=cd.get("is_primary", False),
            relationship_note=cd.get("relationship_note", ""),
            actor=actor,
        )


class GuardianLinkEditForm(BilingualFormMixin, forms.Form):
    """Edit both the linked guardian's contact details and the link itself."""

    full_name = forms.CharField(max_length=150)
    name_bn = forms.CharField(max_length=150, required=False)
    phone = forms.CharField(max_length=20)
    alternate_phone = forms.CharField(max_length=20, required=False)
    email = forms.EmailField(required=False)
    guardian_user = forms.ModelChoiceField(
        queryset=get_user_model().objects.none(), required=False
    )
    relationship = forms.ChoiceField(choices=MemberGuardian.Relationship.choices)
    relationship_note = forms.CharField(max_length=120, required=False)
    is_primary = forms.BooleanField(required=False)

    label_keys = {
        "full_name": "members.guardian.full_name",
        "name_bn": "members.guardian.name_bn",
        "phone": "members.guardian.phone",
        "alternate_phone": "members.guardian.alternate_phone",
        "email": "members.guardian.email",
        "guardian_user": "members.guardian.login_account",
        "relationship": "members.guardian.relationship",
        "relationship_note": "members.guardian.relationship_note",
        "is_primary": "members.guardian.is_primary",
    }
    help_keys = {
        "guardian_user": "members.guardian.login_account_help",
        "relationship_note": "members.guardian.relationship_note_help",
        "is_primary": "members.guardian.is_primary_help",
    }
    placeholder_keys = {
        "full_name": "members.form.full_name_ph",
        "phone": "members.form.phone_ph",
    }
    choice_groups = {"relationship": "relationship"}

    def __init__(self, *args, member=None, link=None, **kwargs):
        self.member = member
        self.link = link
        if link is not None and not args and "initial" not in kwargs and not kwargs.get("data"):
            guardian = link.guardian
            kwargs["initial"] = {
                "full_name": guardian.full_name,
                "name_bn": guardian.name_bn,
                "phone": guardian.phone,
                "alternate_phone": guardian.alternate_phone,
                "email": guardian.email,
                "guardian_user": guardian.user_id,
                "relationship": link.relationship,
                "relationship_note": link.relationship_note,
                "is_primary": link.is_primary,
            }
        super().__init__(*args, **kwargs)
        self.fields["guardian_user"].queryset = linkable_guardian_accounts(
            link.guardian if link is not None else None
        )
        self.fields["guardian_user"].empty_label = self.tr("common.not_linked")
        self.fields["phone"].validators = [make_phone_validator(self.lang)]
        self.fields["alternate_phone"].validators = [make_phone_validator(self.lang)]
        self.fields["relationship"].choices = [("", self.tr("common.choose"))] + list(
            translated_choices(self.lang, "relationship", MemberGuardian.Relationship.choices)
        )
        self.set_required_message("full_name")
        self.set_required_message("phone")
        self.set_required_message("relationship")

    def clean(self):
        cleaned = super().clean()
        user = cleaned.get("guardian_user")
        if user is not None and user.role != Role.PARENT_GUARDIAN:
            self.add_error("guardian_user", self.tr("members.error.guardian_user_role"))
        if (
            cleaned.get("relationship") == MemberGuardian.Relationship.OTHER
            and not (cleaned.get("relationship_note") or "").strip()
        ):
            self.add_error(
                "relationship_note", self.tr("members.guardian.error_note_required")
            )
        return cleaned

    def save(self, actor=None):
        cd = self.cleaned_data
        update_guardian(
            self.link.guardian,
            {
                "full_name": cd["full_name"],
                "name_bn": cd.get("name_bn", ""),
                "phone": cd["phone"],
                "alternate_phone": cd.get("alternate_phone", ""),
                "email": cd.get("email", ""),
                "user": cd.get("guardian_user"),
            },
            actor=actor,
            member=self.member,
        )
        return update_guardian_link(
            self.link,
            cd["relationship"],
            relationship_note=cd.get("relationship_note", ""),
            is_primary=cd.get("is_primary", False),
            actor=actor,
        )


class EmergencyContactForm(BilingualFormMixin, forms.ModelForm):
    label_keys = {
        "name": "members.emergency.name",
        "relationship": "members.emergency.relationship",
        "phone": "members.emergency.phone",
        "alternate_phone": "members.emergency.alternate_phone",
        "is_primary": "members.emergency.is_primary",
    }
    help_keys = {"is_primary": "members.emergency.is_primary_help"}
    placeholder_keys = {
        "name": "members.emergency.name_ph",
        "relationship": "members.emergency.relationship_ph",
        "phone": "members.form.phone_ph",
    }

    class Meta:
        model = EmergencyContact
        fields = ["name", "relationship", "phone", "alternate_phone", "is_primary"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].validators = [make_phone_validator(self.lang)]
        self.fields["alternate_phone"].validators = [make_phone_validator(self.lang)]
        self.set_required_message("name")
        self.set_required_message("relationship")
        self.set_required_message("phone")


class ConsentForm(BilingualFormMixin, forms.Form):
    guardian = forms.ModelChoiceField(queryset=Guardian.objects.none())
    scope = forms.ChoiceField(choices=GuardianConsent.Scope.choices)
    decision = forms.ChoiceField(choices=GuardianConsent.Decision.choices)
    policy_version = forms.CharField(max_length=20, initial=CONSENT_POLICY_VERSION)
    method = forms.ChoiceField(choices=GuardianConsent.Method.choices)
    note = forms.CharField(
        required=False, max_length=255, widget=forms.Textarea(attrs={"rows": 2})
    )

    label_keys = {
        "guardian": "members.consent.guardian",
        "scope": "members.consent.scope",
        "decision": "members.consent.decision",
        "policy_version": "members.consent.policy_version",
        "method": "members.consent.method",
        "note": "members.consent.note",
    }
    help_keys = {
        "policy_version": "members.consent.policy_version_help",
        "note": "members.consent.note_help",
    }
    choice_groups = {
        "scope": "consent_scope",
        "decision": "consent_decision",
        "method": "consent_method",
    }

    def __init__(self, *args, member=None, **kwargs):
        self.member = member
        super().__init__(*args, **kwargs)
        self.fields["guardian"].queryset = (
            Guardian.objects.filter(member_links__member=member)
            .distinct()
            .order_by("full_name", "pk")
            if member is not None
            else Guardian.objects.none()
        )
        self.fields["guardian"].empty_label = self.tr("members.consent.choose_guardian")
        self.fields["scope"].choices = [("", self.tr("common.choose"))] + list(
            translated_choices(self.lang, "consent_scope", GuardianConsent.Scope.choices)
        )
        self.fields["decision"].choices = translated_choices(
            self.lang, "consent_decision", GuardianConsent.Decision.choices
        )
        self.fields["method"].choices = [("", self.tr("common.choose"))] + list(
            translated_choices(self.lang, "consent_method", GuardianConsent.Method.choices)
        )
        self.fields["policy_version"].initial = CONSENT_POLICY_VERSION
        self.set_required_message("guardian")
        self.set_required_message("scope")
        self.set_required_message("decision")
        self.set_required_message("policy_version")
        self.set_required_message("method")

    def clean_guardian(self):
        guardian = self.cleaned_data.get("guardian")
        if guardian is not None and not MemberGuardian.objects.filter(
            member=self.member, guardian=guardian
        ).exists():
            raise ValidationError(self.tr("members.consent.error_unlinked"))
        return guardian


class DocumentUploadForm(BilingualFormMixin, forms.Form):
    document_type = forms.ChoiceField(choices=MemberDocument.DocumentType.choices)
    label = forms.CharField(max_length=100, required=False)
    file = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={"accept": ".pdf,.jpg,.jpeg,.png,.webp"}
        )
    )
    label_keys = {
        "document_type": "members.document.document_type",
        "label": "members.document.label",
        "file": "members.document.file",
    }
    help_keys = {
        "label": "members.document.label_help",
        "file": "members.document.file_help",
    }
    choice_groups = {"document_type": "document_type"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["document_type"].choices = [("", self.tr("common.choose"))] + list(
            translated_choices(
                self.lang, "document_type", MemberDocument.DocumentType.choices
            )
        )
        self.set_required_message("document_type")
        self.set_required_message("file", "members.error.file_required")
        self.fields["file"].error_messages["empty"] = self.tr("members.error.file_required")

    def clean_file(self):
        uploaded = self.cleaned_data.get("file")
        if not uploaded:
            return uploaded
        try:
            validate_private_document(uploaded)
        except ValidationError as exc:
            code = (exc.error_list[0].code if hasattr(exc, "error_list") and exc.error_list else None) or getattr(exc, "code", None)
            messages = {
                "file_type_not_allowed": "members.error.file_type",
                "file_too_large": "members.error.file_size",
                "file_content_mismatch": "members.error.file_content",
                "file_unreadable": "members.error.file_unreadable",
            }
            key = messages.get(code, "members.error.file_type")
            raise ValidationError(self.tr(key), code=code) from exc
        return uploaded
