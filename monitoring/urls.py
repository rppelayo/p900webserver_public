from django.conf.urls import url
from monitoring import views

urlpatterns = [
    url(
        r"^floorplan/design/new_device$",
        views.new_floorplan_dev,
        name="new_floorplan_dev",
    ),
    url(r"^event/$", views.event_view, name="event_view"),
    url(r"^event_update/$", views.event_update, name="event_update"),
    url(r"^event_test/$", views.event_test, name="event_test"),
    url(r"^alert/$", views.alert_view, name="alert_view"),
    url(r"^alert/acknowledge$", views.acknowledge_alert, name="acknowledge_alert"),
    url(r"^alert/acknowledge/all$", views.acknowledge_all, name="acknowledge_all"),
    url(r"^alert/reset_all", views.reset_all, name="reset_all"),
    url(r"^alert/reset", views.reset_alert, name="reset_alert"),
    url(r"^alert/update$", views.alert_update, name="alert_update"),
    url(r"^dashboard/$", views.dashboard_view, name="dashboard_view"),
    url(r"^dashinput_mode/$", views.dashinput_mode, name="dashinput_mode"),
    url(r"^dashinput_view/$", views.dashinput_view, name="dashinput_view"),
    url(r"^floorplan/$", views.konva_view, name="konva_view"),
    url(r"^floorplan/(?P<pk>\d+)$", views.konva_view, name="konva_view"),
    url(r"^floorplan/import/$", views.konva_import, name="konva_import"),
    url(r"^floorplan/import/(?P<pk>\d+)$", views.konva_import, name="konva_import"),
    url(r"^floorplan/import/new_konva/$", views.new_konva, name="new_konva"),
    url(
        r"^floorplan/import/new_konva_device$",
        views.new_konva_dev,
        name="new_konva_dev",
    ),
    url(
        r"^floorplan/import/update_konva/(?P<pk>\d+)$",
        views.update_konva,
        name="update_konva",
    ),
    url(r"^floorplan/import/device$", views.konva_dev_prop, name="konva_dev_prop"),
    url(
        r"^floorplan/import/konva_edit_floorplan/(?P<pk>\d+)$",
        views.konva_edit_floorplan,
        name="konva_edit_floorplan",
    ),
    url(
        r"^floorplan/import/konva_del_floorplan/(?P<pk>\d+)$",
        views.konva_del_floorplan,
        name="konva_del_floorplan",
    ),
    url(r"^floorplan/import/device/info$", views.konva_dev_info, name="konva_dev_info"),
    url(
        r"^floorplan/import/sector/(?P<pk>\d+)$",
        views.konva_edit_sector,
        name="konva_edit_sector",
    ),
    url(
        r"^floorplan/import/command$", views.konva_add_command, name="konva_add_command"
    ),
    url(r"^konva/$", views.konva_test, name="konva_test"),
]
