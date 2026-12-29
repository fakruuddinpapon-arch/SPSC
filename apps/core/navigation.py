"""Role-filtered navigation helpers for the Junior and Management shells."""
from django.urls import reverse

from apps.accounts.permissions import accessible_sections

from .i18n import translate
from .ui_content import (
    JUNIOR_SECTIONS,
    JUNIOR_TILE_ORDER,
    MANAGEMENT_NAV,
    MANAGEMENT_SECTION_ORDER,
    MANAGEMENT_SECTIONS,
)


def section_href(slug):
    if slug == "dashboard":
        return reverse("core:management")
    if slug == "members":
        return reverse("members:list")
    return reverse("core:management_section", kwargs={"section": slug})


def junior_tiles(lang="en"):
    tiles = []
    for slug in JUNIOR_TILE_ORDER:
        detail = JUNIOR_SECTIONS[slug]
        if slug == "profile":
            href = reverse("members:junior_profile")
        else:
            href = reverse("core:junior_section", kwargs={"section": slug})
        tiles.append(
            {
                "slug": slug,
                "label": translate(lang, f"junior.tile.{slug}", default=detail["label"]),
                "icon": detail["icon"],
                "href": href,
            }
        )
    return tiles


def management_nav(user, lang="en"):
    allowed = accessible_sections(user)
    groups = []
    for group_label, slugs in MANAGEMENT_NAV:
        items = []
        for slug in slugs:
            if slug not in allowed:
                continue
            detail = MANAGEMENT_SECTIONS[slug]
            items.append(
                {
                    "slug": slug,
                    "label": translate(lang, f"mgmt.nav.{slug}", default=detail["label"]),
                    "icon": detail["icon"],
                    "phase": translate(lang, f"mgmt.phase.{slug}", default=detail["phase"]),
                    "href": section_href(slug),
                }
            )
        if items:
            groups.append(
                {
                    "label": translate(
                        lang,
                        f"mgmt.group.{group_label.lower()}",
                        default=group_label,
                    ),
                    "items": items,
                }
            )
    return groups


def management_quick_cards(user, lang="en"):
    allowed = accessible_sections(user)
    cards = []
    for slug in MANAGEMENT_SECTION_ORDER:
        if slug == "dashboard" or slug not in allowed:
            continue
        detail = MANAGEMENT_SECTIONS[slug]
        cards.append(
            {
                "slug": slug,
                "label": translate(lang, f"mgmt.nav.{slug}", default=detail["label"]),
                "icon": detail["icon"],
                "phase": translate(lang, f"mgmt.phase.{slug}", default=detail["phase"]),
                "description": translate(
                    lang, f"mgmt.section.{slug}.description", default=detail["description"]
                ),
                "href": section_href(slug),
            }
        )
    return cards
