from apps.accounts.permissions import can_access_management

from .i18n import (
    LANGUAGE_LABELS,
    SUPPORTED_LANGUAGES,
    get_request_language,
)


def experience(request):
    """Expose experience type and interface language for every template.

    Junior members and guardians never see management links in public navigation.
    """
    user = getattr(request, "user", None)
    is_authenticated = bool(user and user.is_authenticated)
    lang = get_request_language(request)
    return {
        "is_junior_user": is_authenticated and not can_access_management(user),
        "lang": lang,
        "is_bengali": lang == "bn",
        "language_labels": LANGUAGE_LABELS,
        "supported_languages": SUPPORTED_LANGUAGES,
    }
