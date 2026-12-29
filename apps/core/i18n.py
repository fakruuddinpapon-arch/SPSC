"""Lightweight English + Bengali translation layer for SPSC ICMS.

The project runs on an 8 GB Windows laptop without gettext/msgfmt tooling, so
Phase 4 uses plain Python catalogs in ``apps.core.translations``. Keys are
looked up in the active language, falling back to English and then to an
optional default (or the key itself).
"""
from .translations import bn as bn_catalog
from .translations import en as en_catalog

SUPPORTED_LANGUAGES = ("en", "bn")
LANGUAGE_LABELS = {
    "en": "English",
    "bn": "বাংলা",
}
DEFAULT_LANGUAGE = "en"
LANGUAGE_SESSION_KEY = "spsc_lang"

_CATALOGS = {
    "en": en_catalog.MESSAGES,
    "bn": bn_catalog.MESSAGES,
}

_MISSING = object()


def normalize_language(value):
    """Return a supported language code, defaulting to English."""
    if value in SUPPORTED_LANGUAGES:
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered.startswith("bn") or lowered.startswith("bang"):
            return "bn"
        if lowered.startswith("en"):
            return "en"
    return DEFAULT_LANGUAGE


def get_request_language(request):
    """Read the language for a request from middleware, session or default."""
    if request is None:
        return DEFAULT_LANGUAGE
    lang = getattr(request, "spsc_lang", None)
    if lang in SUPPORTED_LANGUAGES:
        return lang
    session = getattr(request, "session", None)
    if session is not None:
        return normalize_language(session.get(LANGUAGE_SESSION_KEY))
    return DEFAULT_LANGUAGE


def has_key(lang, key):
    return key in _CATALOGS.get(normalize_language(lang), {})


def translate(lang, key, default=None, **params):
    """Translate ``key`` into ``lang`` with English fallback.

    ``params`` are applied with ``str.format`` when present.
    """
    code = normalize_language(lang)
    catalog = _CATALOGS.get(code, {})
    value = catalog.get(key, _MISSING)
    if value is _MISSING:
        value = _CATALOGS[DEFAULT_LANGUAGE].get(key, _MISSING)
    if value is _MISSING:
        value = default if default is not None else key
    if params:
        try:
            value = value.format(**params)
        except (KeyError, IndexError, ValueError):
            pass
    return value


def choice_label(lang, group, value, fallback=""):
    """Translate a stored choice value, e.g. ``choice.status.active``."""
    key = f"choice.{group}.{value}"
    if has_key(lang, key) or has_key(DEFAULT_LANGUAGE, key):
        return translate(lang, key, default=fallback or value)
    return fallback or value


def translated_choices(lang, group, choices):
    """Return ``(value, label)`` pairs with labels translated into ``lang``."""
    result = []
    for value, label in choices:
        if value in ("", None):
            result.append((value, label))
        else:
            result.append((value, choice_label(lang, group, value, label)))
    return result
