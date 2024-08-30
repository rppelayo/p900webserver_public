from django.conf.urls import url
from notification import views

urlpatterns = [
    url(r"^$", views.notice_index, name="notice_index"),
    url(r"^new$", views.new_notification, name="new_notification"),
    url(r"^edit/(?P<pk>\d+)$", views.edit_notification, name="edit_notification"),
    # url(r'^edit/(?P<pk>\d+)$', views.edit_notification, name = 'edit_notification'),
    url(r"^delete/(?P<pk>\d+)$", views.delete_notification, name="delete_notification"),
    url(
        r"^details/(?P<pk>\d+)$",
        views.notification_details,
        name="notification_details",
    ),
    # url(r'^details/new/(?P<pk>\d+)$', views.new_notidetails, name = 'new_notidetails'),
    # url(r'^details/edit/(?P<pk>\d+)$', views.edit_notidetails, name = 'edit_notidetails'),
    url(r"^details/delete/(?P<pk>\d+)$", views.del_notidetails, name="del_notidetails"),
]
