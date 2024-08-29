from django.conf.urls import url, include
from rest_framework import routers
from api import views

router = routers.DefaultRouter()
#router.register(r'^eventtype', views.EventTypeViewSet)
#router.register(r'^reader', views.DeviceReadersViewSet)

urlpatterns = router.urls

urlpatterns += [
#urlpatterns = [
#    url(r'^eventtypeapi/(?P<pk>[0-9]+)$', views.get_delete_update_eventtype, name="get_update_eventtype"),
#    url(r'^eventtypeapi/$', views.get_post_eventtype, name="get_post_eventtype"),
#    url(r'^readerapi/(?P<pk>[0-9]+)$', views.get_update_reader, name="get_update_reader"),
#    url(r'^readerapi/$', views.get_post_reader, name="get_post_reader"),
#    url(r'^readerapitest/(?P<pk>\d+)$', views.script_test, name="script_test"),
    #url(r'^api-auth/', include('rest_framework.urls', namespace = 'rest_framework')),
    #url(r'^devicestatus/(?P<pk>[0-9]+)/(?P<type>[0-9]+)$', views.DeviceStatusView.as_view(), name="device_status"),
    url(r'^floorplan_script/(?P<pk>\d+)$', views.floorplan_script, name = 'floorplan_script'),
    url(r'^devicestatus/', views.DeviceStatusView.as_view(), name="device_status"),
    url(r'^onlinecontrol/', views.DeviceOnlineControlView.as_view(), name="device_online_control"),
    url(r'^lastevent/', views.DeviceLastEventView.as_view(), name="device_last_event"),
    url(r'^readersetting/(?P<pk>[0-9]+)$', views.DeviceReaderSetting.as_view(), name="reader_setting"),
    url(r'^addcardreader/', views.AddCardReaderView.as_view(), name="add_card_reader"),
    url(r'^checkcardreader/', views.CheckCardReaderView.as_view(), name="check_card_reader"),
    url(r'^addtransaction/', views.AddTransactionView.as_view(), name="add_transaction"),
    url(r'^destinatedreader/', views.DestinatedReaderView.as_view(), name="check_destinated_reader"),
    url(r'^checktransaction/', views.CheckTransactionView.as_view(), name="check_transaction"),
    url(r'^addevent/', views.AddEventView.as_view(), name="add_event"),
]