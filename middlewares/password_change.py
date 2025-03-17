from django.urls import resolve
from django.shortcuts import redirect
from django.contrib import messages

from hardware.views import is_password_policy_enabled


class PasswordChangeMiddleware:
    def process_request(self, request):
        if request.user.is_authenticated:
            is_policy_enabled = is_password_policy_enabled()

            is_first_login = is_policy_enabled and request.user.last_login is None
            is_password_expired = (
                is_policy_enabled and request.user.is_password_expired()
            )

            if is_password_expired or is_first_login:
                resolver_match = resolve(request.path_info)

                if not (
                    resolver_match.namespace == "useracc"
                    and resolver_match.url_name in ["change_password", "logout"]
                ):
                    if is_first_login:
                        request.session["password_change_reason"] = "first_login"
                    elif is_password_expired:
                        request.session["password_change_reason"] = "expired"

                    return redirect("useracc:change_password", pk=request.user.pk)

        return None
