from django.conf.urls import url, include
from rest_framework import routers
from api import views

router = routers.DefaultRouter()

urlpatterns = router.urls

urlpatterns += [
    url(
        r"^floorplan_script/(?P<pk>\d+)$",
        views.floorplan_script,
        name="floorplan_script",
    ),
    url(r"^devicestatus/", views.DeviceStatusView.as_view(), name="device_status"),
    url(
        r"^onlinecontrol/",
        views.DeviceOnlineControlView.as_view(),
        name="device_online_control",
    ),
    url(r"^lastevent/", views.DeviceLastEventView.as_view(), name="device_last_event"),
    url(
        r"^readersetting/(?P<pk>[0-9]+)$",
        views.DeviceReaderSetting.as_view(),
        name="reader_setting",
    ),
    url(r"^addcardreader/", views.AddCardReaderView.as_view(), name="add_card_reader"),
    url(
        r"^checkcardreader/",
        views.CheckCardReaderView.as_view(),
        name="check_card_reader",
    ),
    url(
        r"^addtransaction/", views.AddTransactionView.as_view(), name="add_transaction"
    ),
    url(
        r"^destinatedreader/",
        views.DestinatedReaderView.as_view(),
        name="check_destinated_reader",
    ),
    url(
        r"^checktransaction/",
        views.CheckTransactionView.as_view(),
        name="check_transaction",
    ),
    url(r"^addevent/", views.AddEventView.as_view(), name="add_event"),
    url(r"^login/", views.api_login, name="api_login"),
    url(r"^logout/", views.api_logout, name="api_logout"),
    url(r"^loginstatus/", views.api_loginstatus, name="api_loginstatus"),
]
