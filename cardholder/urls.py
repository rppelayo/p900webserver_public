from django.conf.urls import url
from cardholder import views

urlpatterns = [
    url(r"^$", views.cardholder_index, name="cardholder_index"),
    url(r"^json$", views.ch_json, name="ch_json"),
    url(r"^new$", views.new_cardholder, name="new_cardholder"),
    url(r"^edit/$", views.edit_cardholder, name="edit_cardholder"),
    url(r"^edit/(?P<pk>\d+)$", views.edit_cardholder, name="edit_cardholder"),
    url(r"^delete/$", views.del_ch, name="del_ch"),
    url(r"^delete/(?P<pk>\d+)$", views.del_ch, name="del_ch"),
    url(r"^cards/$", views.card_sum, name="card_sum"),
    url(r"^cards/(?P<pk>\d+)$", views.card_sum, name="card_sum"),
    url(r"^cards/new/$", views.new_card, name="new_card"),
    url(r"^cards/new/(?P<pk>\d+)$", views.new_card, name="new_card"),
    url(r"^cards/edit/(?P<pk>\d+)$", views.edit_card, name="edit_card"),
    url(r"^cards/delete/(?P<pk>\d+)$", views.del_card, name="del_card"),
    url(r"^uag/$", views.uag_index, name="uag_index"),
    # url(r'^uag/new$', views.new_uag, name = 'new_uag'),
    url(r"^uag/edit/(?P<pk>\d+)$", views.edit_uag, name="edit_uag"),
    url(r"^uag/delete/(?P<pk>\d+)$", views.delete_uag, name="delete_uag"),
    url(r"^uag/schedule/(?P<pk>\d+)$", views.uag_schedule, name="uag_schedule"),
    url(
        r"^uag/schedule/(?P<pk>\d+)/(?P<flag>\d+)/$",
        views.uag_schedule,
        name="uag_schedule",
    ),
    url(r"^mlg/$", views.mlg_index, name="mlg_index"),
    url(r"^mlg/new$", views.new_mlg, name="new_mlg"),
    url(r"^mlg/edit/(?P<pk>\d+)$", views.edit_mlg, name="edit_mlg"),
    url(r"^mlg/delete/(?P<pk>\d+)$", views.delete_mlg, name="delete_mlg"),
    url(r"^mlg/settings/(?P<pk>\d+)$", views.mlg_settings, name="mlg_settings"),
    url(r"^department/$", views.department_index, name="department_index"),
    url(r"^department/new$", views.new_department, name="new_department"),
    url(
        r"^department/edit/(?P<pk>\d+)$", views.edit_department, name="edit_department"
    ),
    url(
        r"^department/delete/(?P<pk>\d+)$",
        views.delete_department,
        name="delete_department",
    ),
    url(r"^department/uags_json$", views.department_uag, name="department_uag"),
    url(r"^import/(?P<type>[^/]+)$", views.import_config, name="import_config"),
    url(r"^export/uag$", views.export_uag_config, name="export_uag_config"),
    url(r"^export/card$", views.export_card_config, name="export_card_config"),
]
