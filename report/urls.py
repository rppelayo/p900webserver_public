from django.conf.urls import url
from report import views

# from wkhtmltopdf.views import PDFTemplateView

urlpatterns = [
    url(r"^uag/$", views.uag_report, name="uag_report"),
    url(r"^audit/$", views.audit_report, name="audit_report"),
    url(r"^cardholder/$", views.cardholder_report, name="cardholder_report"),
    url(r"^custom/$", views.custom_report, name="custom_report"),
    url(r"^device/$", views.device_report, name="device_report"),
    url(r"^event/$", views.event_report, name="event_report"),
    url(r"^matrix/$", views.matrix_report, name="matrix_report"),
    url(
        r"^rpt_header/(?P<rpt_title>[^/]+)/(?P<login_id>[^/]+)/$",
        views.rpt_header,
        name="rpt_header",
    ),
    # url(r'^pdf/uag$', views.uag_pdf, name = 'uag_pdf'),
    # url(r'^pdf/audit', views.audit_pdf, name = 'audit_pdf'),
    url(r"^pdf/matrix$", views.matrix_pdf, name="matrix_pdf"),
    url(r"^script_audit/$", views.script_audit_report, name="script_audit_report"),
    url(r"^api_audit/$", views.api_audit_report, name="api_audit_report"),
]
