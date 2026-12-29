from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.accounts.decorators import management_required
from apps.accounts.permissions import (
    can_access_management,
    can_access_section,
)

from .i18n import get_request_language, normalize_language, translate
from .middleware import LanguageMiddleware
from .navigation import junior_tiles, management_nav, management_quick_cards
from .ui_content import (
    JUNIOR_SECTIONS,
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


@require_POST
def set_language(request):
    """Switch the interface language (English/Bengali) and return safely."""
    language = normalize_language(request.POST.get("language"))
    LanguageMiddleware.set_language(request, language)

    next_url = (request.POST.get("next") or "").strip()
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect("core:home")


def _junior_name(user):
    try:
        from apps.members.selectors import junior_display_name

        return junior_display_name(user)
    except Exception:
        return user.display_name


@login_required
def junior_dashboard(request):
    """Child-friendly SPSC Junior home. Profile data is loaded by apps.members."""
    lang = get_request_language(request)
    return render(
        request,
        "junior/dashboard.html",
        {
            "tiles": junior_tiles(lang),
            "junior_name": _junior_name(request.user),
        },
    )


@login_required
def junior_section(request, section):
    detail = JUNIOR_SECTIONS.get(section)
    if detail is None:
        raise Http404("This SPSC Junior section does not exist.")
    lang = get_request_language(request)
    prefix = f"junior.section.{section}"
    translated = {
        **detail,
        "label": translate(lang, f"{prefix}.label", default=detail["label"]),
        "title": translate(lang, f"{prefix}.title", default=detail["title"]),
        "message": translate(lang, f"{prefix}.message", default=detail["message"]),
        "note": translate(lang, f"{prefix}.note", default=detail["note"]),
    }
    return render(
        request,
        "junior/section.html",
        {
            "tiles": junior_tiles(lang),
            "section": {"slug": section, **translated},
        },
    )


@management_required
def management_dashboard(request):
    """Administrative shell dashboard filtered by the signed-in user's role."""
    lang = get_request_language(request)
    member_count = "—"
    member_count_available = can_access_section(request.user, "members")
    if member_count_available:
        from apps.members.models import Member

        member_count = Member.objects.filter(status=Member.Status.ACTIVE).count()
    return render(
        request,
        "management/dashboard.html",
        {
            "nav_groups": management_nav(request.user, lang),
            "active_section": "dashboard",
            "page_title": translate(lang, "mgmt.nav.dashboard", default="Dashboard"),
            "quick_cards": management_quick_cards(request.user, lang),
            "member_count": member_count,
            "member_count_available": member_count_available,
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
    lang = get_request_language(request)
    prefix = f"mgmt.section.{section}"
    translated = {
        **detail,
        "label": translate(lang, f"mgmt.nav.{section}", default=detail["label"]),
        "phase": translate(lang, f"mgmt.phase.{section}", default=detail["phase"]),
        "description": translate(
            lang, f"{prefix}.description", default=detail["description"]
        ),
        "empty_title": translate(
            lang, f"{prefix}.empty_title", default=detail["empty_title"]
        ),
        "message": translate(lang, f"{prefix}.message", default=detail["message"]),
    }
    return render(
        request,
        "management/section.html",
        {
            "nav_groups": management_nav(request.user, lang),
            "active_section": section,
            "page_title": translated["label"],
            "section": {"slug": section, **translated},
        },
    )
