from django.conf.urls import url
from setting import views

urlpatterns = [
    url(r"^holiday/$", views.holiday_index, name="holiday_index"),
    url(r"^holiday_json", views.holiday_json, name="holiday_json"),
    url(r"^holiday/summary", views.holiday_sum, name="holiday_sum"),
    url(r"^holiday/new$", views.new_holiday, name="new_holiday"),
    url(r"^holiday/edit/(?P<pk>\d+)", views.edit_holiday, name="edit_holiday"),
    url(r"^holiday/delete/(?P<pk>\d+)$", views.del_holiday, name="del_holiday"),
    url(r"^schedule/$", views.schedule_index, name="schedule_index"),
    # url(r'^schedule/new/(?P<pk>\d+)$', views.new_schedule, name = 'new_schedule'),
    url(
        r"^schedule/details/(?P<pk>\d+)$",
        views.schedule_details,
        name="schedule_details",
    ),
    url(
        r"^schedule/details/(?P<pk>\d+)/(?P<flag>\d+)/$",
        views.schedule_details,
        name="schedule_details",
    ),
    url(r"^schedule/new/$", views.edit_schedule, name="edit_schedule"),
    url(r"^schedule/edit/(?P<pk>\d+)$", views.edit_schedule, name="edit_schedule"),
    url(
        r"^schedule/delete/(?P<pk>\d+)$", views.delete_schedule, name="delete_schedule"
    ),
    url(r"^schedule/timing_json/(?P<pk>\d+)$", views.timing_json, name="timing_json"),
    # url(r'^schedule/timing/new', views.new_timing, name = 'new_timing'),
    # url(r'^schedule/timing/edit', views.edit_timing, name = 'edit_timing'),
    url(
        r"^schedule/cancel/(?P<pk>\d+)$", views.cancel_schedule, name="cancel_schedule"
    ),
    url(r"^schedule/timing/delete", views.del_timing, name="del_timing"),
    url(r"^guidance/$", views.guidance_index, name="guidance_index"),
    url(r"^guidance/new$", views.new_guidance, name="new_guidance"),
    url(r"^guidance/edit/(?P<pk>\d+)$", views.edit_guidance, name="edit_guidance"),
    url(
        r"^guidance/delete/(?P<pk>\d+)$", views.delete_guidance, name="delete_guidance"
    ),
    url(r"^system/$", views.system_index, name="system_index"),
    url(r"^trigger/$", views.trigger_index, name="trigger_index"),
    url(r"^import/(?P<setting_type>[^/]+)$", views.import_config, name="import_config"),
    url(r"^export/holiday$", views.export_holiday_config, name="export_holiday_config"),
    url(
        r"^export/schedule$",
        views.export_schedule_config,
        name="export_schedule_config",
    ),
]
