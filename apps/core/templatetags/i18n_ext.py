"""Template tags for the lightweight English/Bengali translation layer."""
from django import template

from apps.core.i18n import choice_label, get_request_language, translate

register = template.Library()


def _language_from_context(context):
    return get_request_language(context.get("request")) if context.get("request") else context.get("lang", "en")


@register.simple_tag(takes_context=True)
def tr(context, key, **kwargs):
    """Translate a catalog key for the active request language."""
    return translate(_language_from_context(context), key, **kwargs)


@register.simple_tag(takes_context=True)
def tr_choice(context, value, group):
    """Translate a stored choice value (status, category, scope, etc.)."""
    return choice_label(_language_from_context(context), group, value, fallback=str(value))
