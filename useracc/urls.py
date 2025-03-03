from django.conf.urls import url, include
from useracc import views


urlpatterns = [
    url(r"^$", views.user_index, name="user_index"),
    url(r"^permissions/$", views.permission_index, name="permission_index"),
    url(r"^new_user/$", views.new_user, name="new_user"),
    url(r"^edit_user/(?P<pk>[^/]+)$", views.edit_user, name="edit_user"),
    url(r"^edit_password/(?P<pk>[^/]+)$", views.edit_pw, name="edit_pw"),
    url(
        r"^change_password/(?P<pk>[^/]+)/$",
        views.change_password,
        name="change_password",
    ),
    url(r"^delete_user/(?P<pk>[^/]+)$", views.delete_user, name="delete_user"),
    url(r"^login$", views.login, name="login"),
    url(r"^logout/$", views.logout, name="logout"),
    url(r"^new_role/$", views.new_role, name="new_role"),
    url(r"^edit_role/(?P<pk>\d+)$", views.edit_role, name="edit_role"),
    url(
        r"^edit_role/permissions/(?P<pk>\d+)$",
        views.role_permissions,
        name="role_permissions",
    ),
    url(r"^delete_role/(?P<pk>\d+)$", views.delete_role, name="delete_role"),
    url(r"^api-auth/", include("rest_framework.urls", namespace="rest_framework")),
    url(
        r"^enable-disable/(?P<pk>[a-f0-9\-]+)/$",
        views.enable_disable_user,
        name="enable_disable_user",
    ),
    url(
        r"^user_credential_setting/$",
        views.user_credential_setting,
        name="user_credential_setting",
    ),
]
