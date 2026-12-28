from django.contrib.staticfiles import finders
from django.contrib.auth import get_user_model
from django.template import Context, Template
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role

from .ui_content import JUNIOR_SECTIONS, MANAGEMENT_SECTIONS


class HomePageTests(TestCase):
    def test_home_page_returns_200(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SPSC")
        self.assertTemplateUsed(response, "core/home.html")

    def test_home_page_has_viewport_for_mobile(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'name="viewport"')

    def test_home_page_shows_brand_identity_and_motto(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "From Tara to STAR")
        self.assertContains(response, "Preserving Our Roots, Building Our Future.")
        self.assertContains(response, "Taraj Uddin Sarkar")
        self.assertContains(response, "The Legacy Behind STAR")
        self.assertContains(response, "Austagram, Kishoreganj")

    def test_home_page_links_to_both_shells_and_login(self):
        junior_url = reverse("core:junior")
        management_url = reverse("core:management")
        login_url = reverse("accounts:login")
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, f'href="{junior_url}"')
        self.assertContains(response, f'href="{management_url}"')
        self.assertContains(response, f'href="{login_url}"')

    def test_home_page_uses_brand_placeholder_when_real_asset_absent(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "/static/images/brand/placeholders/logo-primary.svg")
        self.assertContains(response, "/static/images/brand/placeholders/favicon.svg")

    def test_home_page_does_not_link_to_admin(self):
        response = self.client.get(reverse("core:home"))
        self.assertNotContains(response, "/admin/")


class BrandAssetTagTests(TestCase):
    def render_tag(self, name):
        template = Template("{% load brand %}{% brand_asset '" + name + "' %}")
        return template.render(Context()).strip()

    def test_falls_back_to_svg_placeholder(self):
        self.assertEqual(
            self.render_tag("logo-primary"),
            "/static/images/brand/placeholders/logo-primary.svg",
        )

    def test_invalid_asset_name_is_rejected(self):
        with self.assertRaises(ValueError):
            self.render_tag("../../etc")

    def test_placeholder_and_static_files_exist(self):
        for name in ("logo-primary", "logo-sports", "logo-location", "favicon", "jersey-2024"):
            found = finders.find(f"images/brand/placeholders/{name}.svg")
            self.assertIsNotNone(found, f"Missing brand placeholder: {name}")

        for asset in (
            "css/spsc.css",
            "css/public.css",
            "css/junior.css",
            "css/management.css",
            "css/auth.css",
            "js/management.js",
        ):
            self.assertIsNotNone(finders.find(asset), f"Missing static asset: {asset}")


class JuniorShellTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.member = user_model.objects.create_user(
            username="demo_junior",
            password="Fictional-Test-Pass-123",
            role=Role.MEMBER,
            first_name="Demo",
            last_name="Junior",
        )
        self.client.force_login(self.member)

    def test_dashboard_returns_200_and_shows_six_tiles(self):
        response = self.client.get(reverse("core:junior"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "junior/dashboard.html")
        for label in (
            "My Profile",
            "My Sports",
            "My Activities",
            "My Achievements",
            "My Schedule",
            "Club News",
        ):
            self.assertContains(response, label)

    def test_dashboard_shows_signed_in_member_name(self):
        response = self.client.get(reverse("core:junior"))
        self.assertContains(response, "Demo Junior")

    def test_dashboard_has_no_admin_or_management_links(self):
        response = self.client.get(reverse("core:junior"))
        self.assertNotContains(response, "/admin/")
        self.assertNotContains(response, "/management/")

    def test_every_junior_section_renders_without_admin_links(self):
        for slug, detail in JUNIOR_SECTIONS.items():
            url = reverse("core:junior_section", kwargs={"section": slug})
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Section {slug} failed")
            self.assertContains(response, detail["title"])
            self.assertNotContains(response, "/admin/")
            self.assertNotContains(response, "/management/")

    def test_unknown_junior_section_returns_404(self):
        response = self.client.get(
            reverse("core:junior_section", kwargs={"section": "not-a-real-section"})
        )
        self.assertEqual(response.status_code, 404)


class ManagementShellTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.admin = user_model.objects.create_superuser(
            username="demo_admin",
            email="demo.admin@example.test",
            password="Fictional-Admin-Pass-123",
        )
        self.client.force_login(self.admin)

    def test_dashboard_returns_200_and_lists_navigation_modules(self):
        response = self.client.get(reverse("core:management"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "management/dashboard.html")
        for label in (
            "Dashboard",
            "Members",
            "Sports",
            "Cultural",
            "Community",
            "Events",
            "Attendance",
            "Finance",
            "Reports",
            "Settings",
        ):
            self.assertContains(response, label)
        self.assertContains(response, "data-drawer-toggle")
        self.assertContains(response, "SPSC Management")
        self.assertContains(response, "Super Administrator")

    def test_every_management_section_renders(self):
        for slug, detail in MANAGEMENT_SECTIONS.items():
            if slug == "dashboard":
                continue
            url = reverse("core:management_section", kwargs={"section": slug})
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Section {slug} failed")
            self.assertContains(response, detail["label"])
            self.assertContains(response, detail["phase"])

    def test_unknown_management_section_returns_404(self):
        response = self.client.get(
            reverse("core:management_section", kwargs={"section": "not-a-real-section"})
        )
        self.assertEqual(response.status_code, 404)

    def test_dashboard_slug_is_not_a_section(self):
        response = self.client.get(
            reverse("core:management_section", kwargs={"section": "dashboard"})
        )
        self.assertEqual(response.status_code, 404)


class HealthCheckTests(TestCase):
    def test_health_endpoint_reports_ok_with_database(self):
        response = self.client.get(reverse("core:health"))
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["database"], "ok")
        self.assertEqual(payload["service"], "SPSC ICMS")
