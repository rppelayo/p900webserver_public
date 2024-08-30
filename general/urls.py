from django.conf.urls import url
from general import views

# from .views import ListEventTypeView

urlpatterns = [
    url(r"^eventtype/$", views.eventtype_index, name="eventtype_index"),
    url(r"^eventtype/new$", views.new_eventtype, name="new_eventtype"),
    url(r"^eventtype/edit/(?P<pk>\d+)$", views.edit_eventtype, name="edit_eventtype"),
    url(r"^security/$", views.security_index, name="security_index"),
    url(r"^eventcategories/$", views.eventcat_index, name="eventcat_index"),
    url(r"^eventcategories/new$", views.new_eventcat, name="new_eventcat"),
    url(
        r"^eventcategories/edit/(?P<pk>\d+)$", views.edit_eventcat, name="edit_eventcat"
    ),
    url(
        r"^eventcategories/delete/(?P<pk>\d+)$", views.del_eventcat, name="del_eventcat"
    ),
    url(
        r"^eventcategories/eventtype/(?P<pk>\d+)$",
        views.eventcat_details,
        name="eventcat_details",
    ),
]
