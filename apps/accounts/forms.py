from django.contrib.auth.forms import AuthenticationForm


class SpscAuthenticationForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Those details did not match. Please check your username and password and try again.",
        "inactive": "This account is not active. Please contact the club office.",
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {
                "class": "form-input",
                "autocomplete": "username",
                "autofocus": True,
                "placeholder": "Your username",
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "class": "form-input",
                "autocomplete": "current-password",
                "placeholder": "Your password",
            }
        )
