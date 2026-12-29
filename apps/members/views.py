"""Management views for Member Management (Phase 4).

Every view is protected by a Members capability and marked private/no-store.
Sensitive writes are delegated to the service layer.
"""
from pathlib import Path

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.core.i18n import choice_label, get_request_language, translate, translated_choices
from apps.core.navigation import management_nav
from apps.core.storage import private_storage

from .age import AGE_GROUP_CHOICES, birthdate_cutoff
from .decorators import capability_required, private_no_store
from .forms import (
    ConsentForm,
    DocumentUploadForm,
    EmergencyContactForm,
    GuardianLinkEditForm,
    GuardianLinkForm,
    MemberForm,
    MemberStatusForm,
)
from .models import (
    EmergencyContact,
    GuardianConsent,
    Member,
    MemberDocument,
    MemberGuardian,
)
from .permissions import (
    CHANGE_STATUS,
    DELETE_DOCUMENTS,
    MANAGE_CONSENTS,
    MANAGE_DOCUMENTS,
    MANAGE_GUARDIANS,
    MANAGE_MEMBERS,
    VERIFY_DOCUMENTS,
    VIEW_AUDIT,
    VIEW_GUARDIANS,
    VIEW_MEMBERS,
    VIEW_NOTES,
    VIEW_SENSITIVE,
    capabilities_for,
)
from .selectors import (
    audit_events_for,
    consent_history_for,
    current_consent_map,
    documents_for,
    emergency_contacts_for,
    guardian_links_for,
    member_directory,
)
from .services.consents import record_consent
from .services.documents import (
    delete_document,
    record_download,
    upload_document,
    verify_document,
)
from .services.guardians import (
    add_emergency_contact,
    remove_emergency_contact,
    unlink_guardian,
)
from .services.members import (
    activation_blockers,
    allowed_next_statuses,
    change_status,
    create_member,
    update_member,
)
from .validators import content_type_for


def _flags(user):
    caps = capabilities_for(user)
    return {
        "caps": caps,
        "can_manage": MANAGE_MEMBERS in caps,
        "can_change_status": CHANGE_STATUS in caps,
        "can_manage_guardians": MANAGE_GUARDIANS in caps,
        "can_manage_consents": MANAGE_CONSENTS in caps,
        "can_manage_documents": MANAGE_DOCUMENTS in caps,
        "can_verify_documents": VERIFY_DOCUMENTS in caps,
        "can_delete_documents": DELETE_DOCUMENTS in caps,
        "can_view_sensitive": VIEW_SENSITIVE in caps,
        "can_view_notes": VIEW_NOTES in caps,
        "can_view_guardians": VIEW_GUARDIANS in caps,
        "can_view_audit": VIEW_AUDIT in caps,
    }


def _management_context(request, active_section, page_title, **extra):
    lang = get_request_language(request)
    context = {
        "nav_groups": management_nav(request.user, lang),
        "active_section": active_section,
        "page_title": page_title,
    }
    context.update(_flags(request.user))
    context.update(extra)
    return context


def _add_validation_error(form, exc):
    """Copy a service-layer ValidationError onto a bound form."""
    if hasattr(exc, "message_dict"):
        for field, error_messages in exc.message_dict.items():
            target = field if field in form.fields else None
            for message in error_messages:
                form.add_error(target, message)
    else:
        for message in exc.messages:
            form.add_error(None, message)


def _metadata_text(metadata):
    """Render audit metadata as a stable, non-HTML key/value string."""
    if not metadata:
        return "—"
    parts = []
    for key in sorted(metadata):
        value = metadata[key]
        if isinstance(value, bool):
            value = "yes" if value else "no"
        elif isinstance(value, (list, tuple)):
            value = ", ".join(str(item) for item in value)
        parts.append(f"{key}={value}")
    return "; ".join(parts)


def _audit_rows(events):
    for event in events:
        event.metadata_text = _metadata_text(event.metadata)
    return events


# ---------------------------------------------------------------------------
# Directory, create, profile, status
# ---------------------------------------------------------------------------


@capability_required(VIEW_MEMBERS)
@private_no_store
def member_list(request):
    lang = get_request_language(request)
    q = (request.GET.get("q") or "").strip()[:100]
    status = (request.GET.get("status") or "").strip()
    category = (request.GET.get("category") or "").strip()
    age_group = (request.GET.get("age_group") or "").strip()
    if status not in Member.Status.values:
        status = ""
    if category not in Member.MembershipCategory.values:
        category = ""
    if age_group not in dict(AGE_GROUP_CHOICES):
        age_group = ""

    queryset = member_directory(q, status, category, age_group)
    paginator = Paginator(queryset, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    minor_cutoff = birthdate_cutoff(18, timezone.localdate())
    stats = {
        "total": Member.objects.count(),
        "active": Member.objects.filter(status=Member.Status.ACTIVE).count(),
        "pending": Member.objects.filter(status=Member.Status.PENDING).count(),
        "minors": Member.objects.filter(date_of_birth__gt=minor_cutoff).count(),
    }
    context = _management_context(
        request,
        "members",
        translate(lang, "mgmt.nav.members", default="Members"),
        page_obj=page_obj,
        members=page_obj.object_list,
        stats=stats,
        query=q,
        status_filter=status,
        category_filter=category,
        age_group_filter=age_group,
        filters_active=bool(q or status or category or age_group),
        status_choices=translated_choices(lang, "status", Member.Status.choices),
        category_choices=translated_choices(
            lang, "membership_category", Member.MembershipCategory.choices
        ),
        age_group_choices=[
            (value, choice_label(lang, "age_group", value, label))
            for value, label in AGE_GROUP_CHOICES
        ],
        phase=translate(lang, "mgmt.phase.members", default="Phase 4"),
        total_results=paginator.count,
    )
    return render(request, "management/members/list.html", context)


@capability_required(MANAGE_MEMBERS)
@private_no_store
def member_create(request):
    lang = get_request_language(request)
    if request.method == "POST":
        form = MemberForm(request.POST, lang=lang)
        if form.is_valid():
            try:
                member = create_member(form.cleaned_data, actor=request.user)
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(
                    request,
                    translate(
                        lang,
                        "members.message.created",
                        name=member.full_name,
                        membership_id=member.membership_id,
                    ),
                )
                return redirect("members:detail", pk=member.pk)
    else:
        form = MemberForm(lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.form.create_title"),
        form=form,
        form_title=translate(lang, "members.form.create_title"),
        form_lead=translate(lang, "members.form.create_lead"),
        cancel_url=reverse("members:list"),
        submit_label=translate(lang, "members.form.create_submit"),
    )
    return render(request, "management/members/form_page.html", context)


@capability_required(VIEW_MEMBERS)
@private_no_store
def member_detail(request, pk):
    lang = get_request_language(request)
    member = get_object_or_404(
        Member.objects.select_related("user", "created_by"), pk=pk
    )
    flags = _flags(request.user)

    consent_map = current_consent_map(member)
    consent_rows = [
        {"scope": scope, "consent": consent_map.get(scope)}
        for scope in GuardianConsent.Scope.values
    ]
    consent_history = _audit_rows(consent_history_for(member)[:50])
    guardian_links = list(guardian_links_for(member))
    emergency_contacts = list(emergency_contacts_for(member))
    documents = list(documents_for(member)) if flags["can_view_sensitive"] else []
    recent_events = (
        list(_audit_rows(audit_events_for(member)[:6]))
        if flags["can_view_audit"]
        else []
    )
    blockers = [
        translate(lang, key) for key in activation_blockers(member)
    ]
    context = _management_context(
        request,
        "members",
        member.full_name,
        member=member,
        guardian_links=guardian_links,
        emergency_contacts=emergency_contacts,
        consent_rows=consent_rows,
        consent_history=consent_history,
        documents=documents,
        recent_events=recent_events,
        activation_blockers=blockers,
        next_statuses=allowed_next_statuses(member),
    )
    return render(request, "management/members/detail.html", context)


@capability_required(MANAGE_MEMBERS)
@private_no_store
def member_edit(request, pk):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    if request.method == "POST":
        form = MemberForm(request.POST, instance=member, lang=lang)
        if form.is_valid():
            try:
                update_member(member, form.cleaned_data, actor=request.user)
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(request, translate(lang, "members.message.updated"))
                return redirect("members:detail", pk=member.pk)
    else:
        form = MemberForm(instance=member, lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.form.edit_title", name=member.full_name),
        member=member,
        form=form,
        form_title=translate(lang, "members.form.edit_title", name=member.full_name),
        form_lead=translate(lang, "members.form.edit_lead"),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "members.form.edit_submit"),
    )
    return render(request, "management/members/form_page.html", context)


@capability_required(CHANGE_STATUS)
@private_no_store
def member_status(request, pk):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    if request.method == "POST":
        form = MemberStatusForm(request.POST, member=member, lang=lang)
        if form.is_valid():
            try:
                change_status(
                    member,
                    form.cleaned_data["new_status"],
                    actor=request.user,
                    joined_on=form.cleaned_data.get("joined_on"),
                    reason=form.cleaned_data.get("reason", ""),
                )
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(
                    request,
                    translate(
                        lang,
                        "members.message.status_changed",
                        status=choice_label(
                            lang, "status", member.status
                        ),
                    ),
                )
                return redirect("members:detail", pk=member.pk)
    else:
        form = (
            MemberStatusForm(member=member, lang=lang)
            if allowed_next_statuses(member)
            else None
        )
    blockers = [translate(lang, key) for key in activation_blockers(member)]
    context = _management_context(
        request,
        "members",
        translate(lang, "members.status.title"),
        member=member,
        form=form,
        blockers=blockers,
        form_title=translate(lang, "members.status.title"),
        form_lead=translate(lang, "members.status.lead", name=member.full_name),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "members.status.submit"),
        show_blockers=True,
        no_transitions=not allowed_next_statuses(member),
    )
    return render(request, "management/members/form_page.html", context)


# ---------------------------------------------------------------------------
# Guardians and emergency contacts
# ---------------------------------------------------------------------------


def _get_member_for_guardian_action(pk):
    return get_object_or_404(Member, pk=pk)


@capability_required(MANAGE_GUARDIANS)
@private_no_store
def guardian_add(request, pk):
    lang = get_request_language(request)
    member = _get_member_for_guardian_action(pk)
    if request.method == "POST":
        form = GuardianLinkForm(request.POST, member=member, lang=lang)
        if form.is_valid():
            try:
                form.save(actor=request.user)
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(request, translate(lang, "members.message.guardian_linked"))
                return redirect("members:detail", pk=member.pk)
    else:
        form = GuardianLinkForm(member=member, lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.guardian.add_title"),
        member=member,
        form=form,
        form_title=translate(lang, "members.guardian.add_title"),
        form_lead=translate(lang, "members.guardian.add_lead", name=member.full_name),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "members.guardian.add_submit"),
    )
    return render(request, "management/members/form_page.html", context)


@capability_required(MANAGE_GUARDIANS)
@private_no_store
def guardian_edit(request, pk, link_id):
    lang = get_request_language(request)
    member = _get_member_for_guardian_action(pk)
    link = get_object_or_404(
        MemberGuardian.objects.select_related("member", "guardian"),
        pk=link_id,
        member=member,
    )
    if request.method == "POST":
        form = GuardianLinkEditForm(request.POST, member=member, link=link, lang=lang)
        if form.is_valid():
            try:
                form.save(actor=request.user)
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(request, translate(lang, "members.message.guardian_updated"))
                return redirect("members:detail", pk=member.pk)
    else:
        form = GuardianLinkEditForm(member=member, link=link, lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.guardian.edit_title"),
        member=member,
        form=form,
        form_title=translate(lang, "members.guardian.edit_title"),
        form_lead=translate(
            lang,
            "members.guardian.edit_lead",
            name=link.guardian.full_name,
            member=member.full_name,
        ),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "common.save"),
    )
    return render(request, "management/members/form_page.html", context)


@capability_required(MANAGE_GUARDIANS)
@require_POST
@private_no_store
def guardian_unlink(request, pk, link_id):
    lang = get_request_language(request)
    member = _get_member_for_guardian_action(pk)
    link = get_object_or_404(
        MemberGuardian.objects.select_related("member", "guardian"),
        pk=link_id,
        member=member,
    )
    try:
        unlink_guardian(link, actor=request.user)
    except ValidationError as exc:
        for message in exc.messages:
            messages.error(request, message)
    else:
        messages.success(request, translate(lang, "members.message.guardian_unlinked"))
    return redirect("members:detail", pk=member.pk)


@capability_required(MANAGE_GUARDIANS)
@private_no_store
def emergency_add(request, pk):
    lang = get_request_language(request)
    member = _get_member_for_guardian_action(pk)
    if request.method == "POST":
        form = EmergencyContactForm(request.POST, lang=lang)
        if form.is_valid():
            try:
                add_emergency_contact(member, form.cleaned_data, actor=request.user)
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(
                    request, translate(lang, "members.message.emergency_added")
                )
                return redirect("members:detail", pk=member.pk)
    else:
        form = EmergencyContactForm(lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.emergency.add_title"),
        member=member,
        form=form,
        form_title=translate(lang, "members.emergency.add_title"),
        form_lead=translate(lang, "members.emergency.add_lead", name=member.full_name),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "members.emergency.add_submit"),
    )
    return render(request, "management/members/form_page.html", context)


@capability_required(MANAGE_GUARDIANS)
@require_POST
@private_no_store
def emergency_remove(request, pk, contact_id):
    lang = get_request_language(request)
    member = _get_member_for_guardian_action(pk)
    contact = get_object_or_404(EmergencyContact, pk=contact_id, member=member)
    try:
        remove_emergency_contact(contact, actor=request.user)
    except ValidationError as exc:
        for message in exc.messages:
            messages.error(request, message)
    else:
        messages.success(request, translate(lang, "members.message.emergency_removed"))
    return redirect("members:detail", pk=member.pk)


# ---------------------------------------------------------------------------
# Consents
# ---------------------------------------------------------------------------


@capability_required(MANAGE_CONSENTS)
@private_no_store
def consent_add(request, pk):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    if request.method == "POST":
        form = ConsentForm(request.POST, member=member, lang=lang)
        if form.is_valid():
            try:
                record_consent(
                    member,
                    form.cleaned_data["guardian"],
                    form.cleaned_data["scope"],
                    form.cleaned_data["decision"],
                    form.cleaned_data["method"],
                    recorded_by=request.user,
                    policy_version=form.cleaned_data.get("policy_version", "v1"),
                    note=form.cleaned_data.get("note", ""),
                )
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(request, translate(lang, "members.message.consent_recorded"))
                return redirect("members:detail", pk=member.pk)
    else:
        form = ConsentForm(member=member, lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.consent.add_title"),
        member=member,
        form=form,
        form_title=translate(lang, "members.consent.add_title"),
        form_lead=translate(lang, "members.consent.add_lead", name=member.full_name),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "members.consent.add_submit"),
    )
    return render(request, "management/members/form_page.html", context)


# ---------------------------------------------------------------------------
# Private documents
# ---------------------------------------------------------------------------


@capability_required(MANAGE_DOCUMENTS)
@private_no_store
def document_upload(request, pk):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES, lang=lang)
        if form.is_valid():
            try:
                upload_document(
                    member,
                    form.cleaned_data["file"],
                    form.cleaned_data["document_type"],
                    label=form.cleaned_data.get("label", ""),
                    actor=request.user,
                )
            except ValidationError as exc:
                _add_validation_error(form, exc)
            else:
                messages.success(request, translate(lang, "members.message.document_uploaded"))
                return redirect("members:detail", pk=member.pk)
    else:
        form = DocumentUploadForm(lang=lang)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.documents.upload_title"),
        member=member,
        form=form,
        form_title=translate(lang, "members.documents.upload_title"),
        form_lead=translate(lang, "members.documents.upload_lead", name=member.full_name),
        cancel_url=reverse("members:detail", kwargs={"pk": member.pk}),
        submit_label=translate(lang, "members.documents.upload_submit"),
        form_enctype="multipart/form-data",
    )
    return render(request, "management/members/form_page.html", context)


@capability_required(VIEW_SENSITIVE)
@private_no_store
def document_download(request, pk, doc_id):
    member = get_object_or_404(Member, pk=pk)
    document = get_object_or_404(MemberDocument, pk=doc_id, member=member)
    name = document.file.name if document.file else ""
    if not name or not private_storage.exists(name):
        raise Http404("This private document file is missing.")
    extension = Path(name).suffix.lower()
    safe_filename = f"{member.membership_id or member.pk}-{document.document_type}{extension}"
    record_download(document, actor=request.user)
    stream = private_storage.open(name, "rb")
    response = FileResponse(
        stream,
        as_attachment=True,
        filename=safe_filename,
        content_type=content_type_for(name),
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response


@capability_required(VERIFY_DOCUMENTS)
@require_POST
@private_no_store
def document_verify(request, pk, doc_id):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    document = get_object_or_404(MemberDocument, pk=doc_id, member=member)
    note = (request.POST.get("note") or "").strip()[:255]
    verify_document(document, actor=request.user, note=note)
    messages.success(request, translate(lang, "members.message.document_verified"))
    return redirect("members:detail", pk=member.pk)


@capability_required(DELETE_DOCUMENTS)
@require_POST
@private_no_store
def document_delete(request, pk, doc_id):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    document = get_object_or_404(MemberDocument, pk=doc_id, member=member)
    delete_document(document, actor=request.user)
    messages.success(request, translate(lang, "members.message.document_deleted"))
    return redirect("members:detail", pk=member.pk)


# ---------------------------------------------------------------------------
# Audit trail
# ---------------------------------------------------------------------------


@capability_required(VIEW_AUDIT)
@private_no_store
def member_audit(request, pk):
    lang = get_request_language(request)
    member = get_object_or_404(Member, pk=pk)
    paginator = Paginator(audit_events_for(member), 30)
    page_obj = paginator.get_page(request.GET.get("page"))
    _audit_rows(page_obj.object_list)
    context = _management_context(
        request,
        "members",
        translate(lang, "members.audit.title"),
        member=member,
        page_obj=page_obj,
        total_events=paginator.count,
    )
    return render(request, "management/members/audit.html", context)
