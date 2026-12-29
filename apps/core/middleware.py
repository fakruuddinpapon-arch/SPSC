"""Request middleware for SPSC ICMS."""
from .i18n import LANGUAGE_SESSION_KEY, get_request_language, normalize_language


class LanguageMiddleware:
    """Attach the session language (English or Bengali) to every request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.spsc_lang = get_request_language(request)
        response = self.get_response(request)
        return response

    @staticmethod
    def set_language(request, language):
        language = normalize_language(language)
        request.session[LANGUAGE_SESSION_KEY] = language
        request.spsc_lang = language
        return language
