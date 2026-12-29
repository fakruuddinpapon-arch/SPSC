"""Tests for Phase 4: Member Management, consents, private documents and Junior profiles."""
import shutil
import tempfile
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Role, User
from apps.core.storage import private_storage
from apps.members.models import (
    EmergencyContact,
    Guardian,
    GuardianConsent,
    Member,
    MemberAuditEvent,
    MemberDocument,
    MemberGuardian,
)
from apps.members.services.consents import has_current_consent, record_consent
from apps.members.services.documents import delete_document, upload_document
from apps.members.services.guardians import (
    add_emergency_contact,
    create_guardian,
    link_guardian,
)
from apps.members.services.members import (
    activation_blockers,
    change_status,
    create_member,
)


def dob_for_age(years):
    return timezone.localdate() - timedelta(days=years * 365 + 5)


def make_user(username, role, **extra):
    return User.objects.create_user(
        username=username, password="Test-pass-12345", role=role, **extra
    )


def make_minor(actor=None, **overrides):
    data = {
        "full_name": "Synthetic Junior Member",
        "date_of_birth": dob_for_age(10),
        "membership_category": Member.MembershipCategory.JUNIOR,
        "phone": "+880 1712 345678",
    }
    data.update(overrides)
    return create_member(data, actor=actor)


class MemberServiceTests(TestCase):
    def test_create_member_assigns_membership_id_and_audit(self):
        admin = make_user("admin", Role.SUPER_ADMIN)
        member = make_minor(actor=admin)

        self.assertEqual(member.status, Member.Status.PENDING)
        self.assertTrue(member.membership_id.startswith("SPSC-"))
        self.assertIn(f"{member.pk:05d}", member.membership_id)
        self.assertTrue(
            MemberAuditEvent.objects.filter(
                member=member, action=MemberAuditEvent.Action.CREATED
            ).exists()
        )

    def test_minor_activation_requires_guardian_consent_and_emergency_contact(self):
        member = make_minor()
        blockers = activation_blockers(member)
        self.assertIn("members.status.blocker.joined_on", blockers)
        self.assertIn("members.status.blocker.guardian", blockers)
        self.assertIn("members.status.blocker.consent", blockers)
        self.assertIn("members.status.blocker.emergency", blockers)

        member.joined_on = timezone.localdate()
        member.save(update_fields=["joined_on"])
        guardian = create_guardian(
            {"full_name": "Synthetic Guardian", "phone": "+880 1812 345678"}
        )
        link_guardian(member, guardian, "mother")
        add_emergency_contact(
            member,
            {
                "name": "Synthetic Contact",
                "relationship": "Uncle",
                "phone": "+880 1912 345678",
            },
        )
        record_consent(
            member,
            guardian,
            GuardianConsent.Scope.MEMBERSHIP,
            GuardianConsent.Decision.GRANTED,
            GuardianConsent.Method.PAPER_FORM,
        )
        self.assertEqual(activation_blockers(member), [])

        change_status(member, Member.Status.ACTIVE)
        member.refresh_from_db()
        self.assertEqual(member.status, Member.Status.ACTIVE)

    def test_disallowed_status_transition_is_rejected(self):
        member = make_minor()
        with self.assertRaises(ValidationError):
            change_status(member, Member.Status.SUSPENDED)
        member.refresh_from_db()
        self.assertEqual(member.status, Member.Status.PENDING)

    def test_first_guardian_becomes_primary_and_second_does_not(self):
        member = make_minor()
        g1 = create_guardian({"full_name": "Guardian One", "phone": "+880 1712 345678"})
        g2 = create_guardian({"full_name": "Guardian Two", "phone": "+880 1812 345678"})
        link1 = link_guardian(member, g1, "father")
        link2 = link_guardian(member, g2, "mother")
        self.assertTrue(link1.is_primary)
        self.assertFalse(link2.is_primary)

    def test_consent_supersedes_previous_and_requires_linked_guardian(self):
        member = make_minor()
        guardian = create_guardian(
            {"full_name": "Synthetic Guardian", "phone": "+880 1712 345678"}
        )
        with self.assertRaises(ValidationError):
            record_consent(
                member,
                guardian,
                GuardianConsent.Scope.MEMBERSHIP,
                GuardianConsent.Decision.GRANTED,
                GuardianConsent.Method.PAPER_FORM,
            )

        link_guardian(member, guardian, "mother")
        record_consent(
            member,
            guardian,
            GuardianConsent.Scope.MEMBERSHIP,
            GuardianConsent.Decision.GRANTED,
            GuardianConsent.Method.PAPER_FORM,
        )
        self.assertTrue(has_current_consent(member, "membership"))

        record_consent(
            member,
            guardian,
            GuardianConsent.Scope.MEMBERSHIP,
            GuardianConsent.Decision.WITHDRAWN,
            GuardianConsent.Method.IN_PERSON,
        )
        self.assertFalse(has_current_consent(member, "membership"))
        self.assertEqual(
            GuardianConsent.objects.filter(member=member, scope="membership").count(), 2
        )
        self.assertEqual(
            GuardianConsent.objects.filter(member=member, is_current=True).count(), 1
        )


class PrivateDocumentTests(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="spsc-private-test-")
        self.override = override_settings(PRIVATE_MEDIA_ROOT=self.temp_dir)
        self.override.enable()
        self.member = make_minor()

    def tearDown(self):
        self.override.disable()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_upload_keeps_file_private_and_delete_removes_file(self):
        upload = SimpleUploadedFile(
            "birth.pdf", b"%PDF-1.4\nsynthetic test document\n", content_type="application/pdf"
        )
        document = upload_document(self.member, upload, "birth_registration")
        stored_name = document.file.name
        self.assertTrue(stored_name.endswith(".pdf"))
        self.assertNotIn("birth.pdf", stored_name)
        self.assertTrue(private_storage.exists(stored_name))
        with self.assertRaises(NotImplementedError):
            private_storage.url(stored_name)
        self.assertTrue(
            MemberAuditEvent.objects.filter(
                member=self.member, action=MemberAuditEvent.Action.DOCUMENT_UPLOADED
            ).exists()
        )

        delete_document(document)
        self.assertFalse(MemberDocument.objects.filter(pk=document.pk).exists())
        self.assertFalse(private_storage.exists(stored_name))

    def test_mismatched_file_content_is_rejected(self):
        upload = SimpleUploadedFile(
            "fake.pdf", b"not really a pdf", content_type="application/pdf"
        )
        with self.assertRaises(ValidationError):
            upload_document(self.member, upload, "birth_registration")


class MemberViewPermissionTests(TestCase):
    def setUp(self):
        self.super_admin = make_user("super", Role.SUPER_ADMIN, is_superuser=True)
        self.president = make_user("president", Role.PRESIDENT)
        self.sports = make_user("sports", Role.SPORTS_SECRETARY)
        self.coach = make_user("coach", Role.COACH)
        self.member_user = make_user("memberuser", Role.MEMBER)
        self.guardian_user = make_user("guardianuser", Role.PARENT_GUARDIAN)
        self.member = make_minor(
            internal_notes="sensitive internal note", user=self.member_user
        )
        self.guardian = create_guardian(
            {
                "full_name": "Synthetic Guardian",
                "phone": "+880 1712 345678",
                "user": self.guardian_user,
            }
        )
        link_guardian(self.member, self.guardian, "mother")

    def test_list_and_detail_permissions(self):
        self.client.force_login(self.super_admin)
        response = self.client.get(reverse("members:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.member.full_name)
        self.assertContains(response, "Phase 4")

        response = self.client.get(reverse("members:detail", args=[self.member.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "sensitive internal note")

        self.client.force_login(self.sports)
        self.assertEqual(self.client.get(reverse("members:list")).status_code, 200)
        response = self.client.get(reverse("members:detail", args=[self.member.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "sensitive internal note")

        self.client.force_login(self.coach)
        self.assertEqual(self.client.get(reverse("members:list")).status_code, 403)

        self.client.force_login(self.member_user)
        self.assertEqual(self.client.get(reverse("members:list")).status_code, 403)

    def test_president_can_create_and_analyst_cannot(self):
        self.client.force_login(self.president)
        response = self.client.post(
            reverse("members:create"),
            {
                "full_name": "Created By President",
                "date_of_birth": dob_for_age(12).isoformat(),
                "membership_category": "junior",
                "phone": "+880 1712 345678",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Member.objects.filter(full_name="Created By President").exists())

        self.client.force_login(self.sports)
        self.assertEqual(self.client.get(reverse("members:create")).status_code, 403)

    def test_junior_member_sees_own_profile_only(self):
        self.client.force_login(self.member_user)
        response = self.client.get(reverse("members:junior_profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Profile")
        self.assertNotContains(response, "/management/")
        self.assertNotContains(response, "/admin/")

    def test_guardian_sees_linked_child_only(self):
        other_child = make_minor(full_name="Other Synthetic Child")
        self.client.force_login(self.guardian_user)

        response = self.client.get(
            reverse("members:junior_child_detail", args=[self.member.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.member.full_name)

        response = self.client.get(
            reverse("members:junior_child_detail", args=[other_child.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_staff_never_sees_junior_profile_data(self):
        self.client.force_login(self.super_admin)
        response = self.client.get(reverse("members:junior_profile"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "junior/staff_notice.html")
        self.assertNotContains(response, self.member.full_name)
