from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.urls import reverse

from apps.accounts.decorators import management_required
from apps.accounts.permissions import (
    accessible_sections,
    can_access_management,
    can_access_section,
)

from .ui_content import (
    JUNIOR_SECTIONS,
    JUNIOR_TILE_ORDER,
    MANAGEMENT_NAV,
    MANAGEMENT_SECTION_ORDER,
    MANAGEMENT_SECTIONS,
)


def home(request):
    """Public homepage with SPSC brand identity and entry points to both shells."""
    return render(request, "core/home.html")


def health(request):
    """Liveness/readiness probe used by hosting and monitoring."""
    try:
        connection.ensure_connection()
    except Exception:
        return JsonResponse({"status": "error", "database": "unavailable"}, status=503)
    return JsonResponse({"status": "ok", "database": "ok", "service": "SPSC ICMS"})


def _junior_tiles():
    tiles = []
    for slug in JUNIOR_TILE_ORDER:
        detail = JUNIOR_SECTIONS[slug]
        tiles.append(
            {
                "slug": slug,
                "label": detail["label"],
                "icon": detail["icon"],
                "href": reverse("core:junior_section", kwargs={"section": slug}),
            }
        )
    return tiles


def _management_nav(user):
    allowed = accessible_sections(user)
    groups = []
    for group_label, slugs in MANAGEMENT_NAV:
        items = []
        for slug in slugs:
            if slug not in allowed:
                continue
            detail = MANAGEMENT_SECTIONS[slug]
            if slug == "dashboard":
                href = reverse("core:management")
            else:
                href = reverse("core:management_section", kwargs={"section": slug})
            items.append(
                {
                    "slug": slug,
                    "label": detail["label"],
                    "icon": detail["icon"],
                    "phase": detail["phase"],
                    "href": href,
                }
            )
        if items:
            groups.append({"label": group_label, "items": items})
    return groups


@login_required
def junior_dashboard(request):
    """Child-friendly SPSC Junior home. Interface preview, no member data yet."""
    return render(
        request,
        "junior/dashboard.html",
        {
            "tiles": _junior_tiles(),
        },
    )


@login_required
def junior_section(request, section):
    detail = JUNIOR_SECTIONS.get(section)
    if detail is None:
        raise Http404("This SPSC Junior section does not exist.")
    return render(
        request,
        "junior/section.html",
        {
            "tiles": _junior_tiles(),
            "section": {"slug": section, **detail},
        },
    )


@management_required
def management_dashboard(request):
    """Administrative shell dashboard filtered by the signed-in user's role."""
    return render(
        request,
        "management/dashboard.html",
        {
            "nav_groups": _management_nav(request.user),
            "active_section": "dashboard",
            "page_title": "Dashboard",
            "quick_cards": [
                {
                    "slug": slug,
                    "label": MANAGEMENT_SECTIONS[slug]["label"],
                    "icon": MANAGEMENT_SECTIONS[slug]["icon"],
                    "phase": MANAGEMENT_SECTIONS[slug]["phase"],
                    "description": MANAGEMENT_SECTIONS[slug]["description"],
                    "href": reverse("core:management_section", kwargs={"section": slug}),
                }
                for slug in MANAGEMENT_SECTION_ORDER
                if slug != "dashboard" and can_access_section(request.user, slug)
            ],
            "member_count": "—",
        },
    )


@login_required
def management_section(request, section):
    if not can_access_management(request.user):
        raise PermissionDenied("You do not have permission to open the management area.")
    detail = MANAGEMENT_SECTIONS.get(section)
    if detail is None or section == "dashboard":
        raise Http404("This management section does not exist.")
    if not can_access_section(request.user, section):
        raise PermissionDenied("Your role does not have access to this section.")
    return render(
        request,
        "management/section.html",
        {
            "nav_groups": _management_nav(request.user),
            "active_section": section,
            "page_title": detail["label"],
            "section": {"slug": section, **detail},
        },
    )
