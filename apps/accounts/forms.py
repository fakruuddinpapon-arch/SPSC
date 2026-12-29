from django.contrib.auth.forms import AuthenticationForm

from apps.core.i18n import get_request_language, translate


class SpscAuthenticationForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Those details did not match. Please check your username and password and try again.",
        "inactive": "This account is not active. Please contact the club office.",
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        lang = get_request_language(request)
        self.error_messages = {
            **self.error_messages,
            "invalid_login": translate(lang, "login.error_invalid", default=self.error_messages["invalid_login"]),
            "inactive": translate(lang, "login.error_inactive", default=self.error_messages["inactive"]),
        }
        self.fields["username"].widget.attrs.update(
            {
                "class": "form-input",
                "autocomplete": "username",
                "autofocus": True,
                "placeholder": translate(lang, "login.username_placeholder", default="Your username"),
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "class": "form-input",
                "autocomplete": "current-password",
                "placeholder": translate(lang, "login.password_placeholder", default="Your password"),
            }
        )
