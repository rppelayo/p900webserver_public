from datetime import datetime
from django.conf.urls import patterns, url, include
from django.conf import settings
from django.http import HttpResponseRedirect


urlpatterns = patterns(
    "",
    url(r"^$", "monitoring.views.dashboard_view", name="dashboard_view"),
    (
        r"^favicon.ico/$",
        lambda x: HttpResponseRedirect(settings.STATIC_URL + "favicon.ico"),
    ),
    (r"^users/", include("useracc.urls", namespace="useracc")),
    (r"^cardholder/", include("cardholder.urls", namespace="cardholder")),
    (r"^general/", include("general.urls", namespace="general")),
    (r"^hardware/", include("hardware.urls", namespace="hardware")),
    (r"^monitoring/", include("monitoring.urls", namespace="monitoring")),
    (r"^notification/", include("notification.urls", namespace="notification")),
    (r"^script/", include("script.urls", namespace="script")),
    (r"^report/", include("report.urls", namespace="report")),
    (r"^setting/", include("setting.urls", namespace="setting")),
    (r"^api/", include("api.urls")),
    (
        r"^media/(?P<path>.*)$",
        "django.views.static.serve",
        {"document_root": settings.MEDIA_ROOT},
    ),
)
