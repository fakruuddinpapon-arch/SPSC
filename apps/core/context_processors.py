from apps.accounts.permissions import can_access_management


def experience(request):
    """Expose which experience the signed-in user belongs to.

    Junior members and guardians never see management links in public navigation.
    """
    user = getattr(request, "user", None)
    is_authenticated = bool(user and user.is_authenticated)
    return {
        "is_junior_user": is_authenticated and not can_access_management(user),
    }
