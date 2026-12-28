from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from .models import Role
from .permissions import (
    ALL_MANAGEMENT_SECTIONS,
    accessible_sections,
    can_access_management,
    can_access_section,
)

PASSWORD = "Fictional-Test-Pass-123"


def make_user(username, role=Role.MEMBER, **extra):
    return get_user_model().objects.create_user(
        username=username,
        password=extra.pop("password", PASSWORD),
        role=role,
        **extra,
    )


class CustomUserModelTests(TestCase):
    def test_auth_user_model_is_custom_user(self):
        self.assertEqual(settings.AUTH_USER_MODEL, "accounts.User")

    def test_create_user_stores_hashed_password(self):
        raw_password = "Fictional-Test-Pass-123"
        user = make_user("demo_member", password=raw_password)
        self.assertTrue(user.check_password(raw_password))
        self.assertNotEqual(user.password, raw_password)

    def test_new_user_defaults_to_member_role(self):
        user = make_user("demo_default")
        self.assertEqual(user.role, Role.MEMBER)

    def test_superuser_can_be_created_with_super_admin_role(self):
        admin = get_user_model().objects.create_superuser(
            username="demo_admin",
            email="demo.admin@example.test",
            password="Fictional-Admin-Pass-123",
        )
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)
        self.assertEqual(admin.role, Role.SUPER_ADMIN)

    def test_display_properties(self):
        user = make_user("demo_name", first_name="Demo", last_name="Member")
        self.assertEqual(user.display_name, "Demo Member")
        self.assertEqual(user.initials, "DM")

    def test_weak_password_is_rejected_by_validators(self):
        with self.assertRaises(ValidationError):
            validate_password("short", user=None)


class RolePermissionTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_super_admin_can_access_every_management_section(self):
        admin = get_user_model().objects.create_superuser(
            username="perm_admin", email="perm.admin@example.test", password=PASSWORD
        )
        self.assertEqual(accessible_sections(admin), ALL_MANAGEMENT_SECTIONS)
        self.assertTrue(can_access_management(admin))
        for section in ALL_MANAGEMENT_SECTIONS:
            self.assertTrue(can_access_section(admin, section))

    def test_member_and_guardian_have_no_management_access(self):
        for role in (Role.MEMBER, Role.PARENT_GUARDIAN):
            user = make_user(f"perm_{role}", role=role)
            self.assertEqual(accessible_sections(user), frozenset())
            self.assertFalse(can_access_management(user))
            self.assertFalse(can_access_section(user, "dashboard"))

    def test_treasurer_sees_only_dashboard_finance_reports(self):
        user = make_user("perm_treasurer", role=Role.TREASURER)
        self.assertEqual(accessible_sections(user), frozenset({"dashboard", "finance", "reports"}))
        self.assertTrue(can_access_section(user, "finance"))
        self.assertFalse(can_access_section(user, "members"))
        self.assertFalse(can_access_section(user, "settings"))

    def test_coach_has_limited_access(self):
        user = make_user("perm_coach", role=Role.COACH)
        self.assertEqual(accessible_sections(user), frozenset({"dashboard", "sports", "attendance"}))
        self.assertTrue(can_access_section(user, "sports"))
        self.assertFalse(can_access_section(user, "finance"))
        self.assertFalse(can_access_section(user, "cultural"))

    def test_president_oversight_without_settings(self):
        user = make_user("perm_president", role=Role.PRESIDENT)
        self.assertTrue(can_access_section(user, "finance"))
        self.assertTrue(can_access_section(user, "members"))
        self.assertFalse(can_access_section(user, "settings"))

    def test_anonymous_user_has_no_access(self):
        from django.contrib.auth.models import AnonymousUser

        anonymous = AnonymousUser()
        self.assertEqual(accessible_sections(anonymous), frozenset())
        self.assertFalse(can_access_management(anonymous))
        self.assertFalse(can_access_section(anonymous, "dashboard"))


class AuthenticationFlowTests(TestCase):
    def setUp(self):
        cache.clear()
        self.member = make_user("login_member", role=Role.MEMBER)
        self.treasurer = make_user("login_treasurer", role=Role.TREASURER)
        self.coach = make_user("login_coach", role=Role.COACH)
        self.president = make_user("login_president", role=Role.PRESIDENT)
        self.super_admin = get_user_model().objects.create_superuser(
            username="login_admin", email="login.admin@example.test", password=PASSWORD
        )

    def login(self, username, password=PASSWORD, **extra):
        data = {"username": username, "password": password}
        data.update(extra)
        return self.client.post(reverse("accounts:login"), data)

    # --- Login page & flow -------------------------------------------------

    def test_login_page_renders_brand_form_and_csrf(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/login.html")
        self.assertContains(response, "Welcome back")
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, "logo-primary.svg")

    def test_login_redirects_member_to_junior(self):
        response = self.login("login_member")
        self.assertRedirects(response, reverse("core:junior"))
        self.assertEqual(self.client.get(reverse("core:junior")).status_code, 200)

    def test_login_redirects_management_role_to_management_dashboard(self):
        response = self.login("login_treasurer")
        self.assertRedirects(response, reverse("core:management"))

    def test_login_respects_safe_next_for_management_role(self):
        next_url = reverse("core:management_section", kwargs={"section": "finance"})
        response = self.login("login_treasurer", next=next_url)
        self.assertRedirects(response, next_url)

    def test_login_ignores_external_next(self):
        response = self.login("login_treasurer", next="https://evil.example/steal")
        self.assertRedirects(response, reverse("core:management"))

    def test_invalid_login_shows_generic_error_and_does_not_authenticate(self):
        response = self.login("login_member", password="Wrong-Password-123")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "did not match")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_inactive_user_cannot_login(self):
        user = make_user("login_inactive", role=Role.MEMBER)
        user.is_active = False
        user.save(update_fields=["is_active"])
        response = self.login("login_inactive")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_rate_limit_blocks_after_five_failed_attempts(self):
        for _ in range(5):
            response = self.login("login_treasurer", password="Wrong-Password-123")
            self.assertEqual(response.status_code, 200)
        blocked = self.login("login_treasurer")
        self.assertEqual(blocked.status_code, 200)
        self.assertContains(blocked, "Too many failed login attempts")
        self.assertNotIn("_auth_user_id", self.client.session)

        cache.clear()
        self.assertRedirects(self.login("login_treasurer"), reverse("core:management"))

    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.member)
        get_response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(get_response.status_code, 405)
        post_response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(post_response, reverse("core:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_is_csrf_protected(self):
        csrf_client = Client(enforce_csrf_checks=True)
        blocked = csrf_client.post(
            reverse("accounts:login"), {"username": "login_treasurer", "password": PASSWORD}
        )
        self.assertEqual(blocked.status_code, 403)

        page = csrf_client.get(reverse("accounts:login"))
        token = page.cookies["csrftoken"].value
        allowed = csrf_client.post(
            reverse("accounts:login"),
            {"username": "login_treasurer", "password": PASSWORD, "csrfmiddlewaretoken": token},
        )
        self.assertEqual(allowed.status_code, 302)

    # --- Access control on shells -----------------------------------------

    def test_anonymous_is_redirected_to_login_from_both_shells(self):
        login_url = reverse("accounts:login")
        for url in (
            reverse("core:management"),
            reverse("core:management_section", kwargs={"section": "members"}),
            reverse("core:junior"),
            reverse("core:junior_section", kwargs={"section": "sports"}),
        ):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertTrue(response["Location"].startswith(f"{login_url}?next="), response["Location"])

    def test_member_cannot_open_management_but_can_open_junior(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse("core:management")).status_code, 403)
        self.assertEqual(
            self.client.get(
                reverse("core:management_section", kwargs={"section": "members"})
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get(reverse("core:junior")).status_code, 200)
        self.assertEqual(
            self.client.get(
                reverse("core:junior_section", kwargs={"section": "profile"})
            ).status_code,
            200,
        )

    def test_parent_guardian_cannot_open_management_but_can_open_junior(self):
        guardian = make_user("login_guardian", role=Role.PARENT_GUARDIAN)
        self.client.force_login(guardian)
        self.assertEqual(self.client.get(reverse("core:management")).status_code, 403)
        self.assertEqual(self.client.get(reverse("core:junior")).status_code, 200)

    def test_member_homepage_hides_management_links(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, reverse("core:management"))
        self.assertNotContains(response, "/management/")

    def test_treasurer_dashboard_and_nav_show_only_allowed_sections(self):
        self.client.force_login(self.treasurer)
        response = self.client.get(reverse("core:management"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("core:management_section", kwargs={"section": "finance"}))
        self.assertContains(response, reverse("core:management_section", kwargs={"section": "reports"}))
        self.assertNotContains(response, reverse("core:management_section", kwargs={"section": "members"}))
        self.assertNotContains(response, reverse("core:management_section", kwargs={"section": "settings"}))
        self.assertContains(response, "login_treasurer")
        self.assertContains(response, "Treasurer")

    def test_treasurer_cannot_open_members_or_settings_section(self):
        self.client.force_login(self.treasurer)
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "finance"})).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "members"})).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "settings"})).status_code,
            403,
        )

    def test_coach_can_open_sports_but_not_finance(self):
        self.client.force_login(self.coach)
        self.assertEqual(self.client.get(reverse("core:management")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "sports"})).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "attendance"})).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "finance"})).status_code,
            403,
        )

    def test_president_can_open_members_and_finance_but_not_settings(self):
        self.client.force_login(self.president)
        for section in ("members", "finance", "reports"):
            self.assertEqual(
                self.client.get(
                    reverse("core:management_section", kwargs={"section": section})
                ).status_code,
                200,
                section,
            )
        self.assertEqual(
            self.client.get(reverse("core:management_section", kwargs={"section": "settings"})).status_code,
            403,
        )

    def test_super_admin_can_open_every_management_section(self):
        self.client.force_login(self.super_admin)
        self.assertEqual(self.client.get(reverse("core:management")).status_code, 200)
        for section in ALL_MANAGEMENT_SECTIONS - {"dashboard"}:
            response = self.client.get(
                reverse("core:management_section", kwargs={"section": section})
            )
            self.assertEqual(response.status_code, 200, section)
        self.assertEqual(self.client.get(reverse("core:junior")).status_code, 200)

    def test_management_unknown_section_is_404_for_admin_and_403_for_member(self):
        unknown = reverse("core:management_section", kwargs={"section": "not-real"})
        self.client.force_login(self.super_admin)
        self.assertEqual(self.client.get(unknown).status_code, 404)
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(unknown).status_code, 403)
