from django.urls import resolve
from django.shortcuts import redirect
from django.contrib import messages

from hardware.views import is_password_policy_enabled


class PasswordChangeMiddleware:
    def process_request(self, request):
        if request.user.is_authenticated:
            if is_password_policy_enabled() and request.user.is_password_expired():
                resolver_match = resolve(request.path_info)
                if not (
                    resolver_match.namespace == "useracc"
                    and resolver_match.url_name in ["change_password", "logout"]
                ):
                    messages.error(
                        request, "Your password has expired. Please change it now."
                    )
                    return redirect("useracc:change_password", pk=request.user.pk)
        return None
