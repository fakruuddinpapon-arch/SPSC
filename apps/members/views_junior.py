"""SPSC Junior profile views (member, guardian and staff notice).

Strict isolation: members only see their own linked profile, guardians only
see children explicitly linked to them, and staff never see profiles here.
"""
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

from apps.accounts.models import Role
from apps.accounts.permissions import can_access_management

from .decorators import private_no_store
from .models import GuardianConsent
from .selectors import (
    child_for_guardian,
    children_for_guardian,
    current_consent_map,
    emergency_contacts_for,
    guardian_for_user,
    guardian_links_for,
    member_for_user,
)


def _consent_rows(member):
    consent_map = current_consent_map(member)
    return [
        {"scope": scope, "consent": consent_map.get(scope)}
        for scope in GuardianConsent.Scope.values
    ]


@login_required
@private_no_store
def junior_profile(request):
    user = request.user
    if can_access_management(user):
        return render(request, "junior/staff_notice.html")

    if user.role == Role.PARENT_GUARDIAN:
        guardian = guardian_for_user(user)
        children = list(children_for_guardian(guardian)) if guardian else []
        return render(
            request,
            "junior/guardian_children.html",
            {
                "guardian_profile": guardian,
                "children": children,
            },
        )

    member = member_for_user(user)
    guardian_contacts = []
    if member and member.is_minor:
        guardian_contacts = list(guardian_links_for(member))
    return render(
        request,
        "junior/profile.html",
        {
            "member_profile": member,
            "guardian_contacts": guardian_contacts,
        },
    )


@login_required
@private_no_store
def junior_child_detail(request, pk):
    user = request.user
    if can_access_management(user) or user.role != Role.PARENT_GUARDIAN:
        raise Http404("This profile page does not exist.")
    guardian = guardian_for_user(user)
    child = child_for_guardian(guardian, pk)
    if child is None:
        raise Http404("This profile page does not exist.")
    return render(
        request,
        "junior/child_detail.html",
        {
            "child": child,
            "guardian_profile": guardian,
            "guardian_links": list(guardian_links_for(child)),
            "emergency_contacts": list(emergency_contacts_for(child)),
            "consent_rows": _consent_rows(child),
        },
    )
