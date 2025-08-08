from django.conf.urls import url
from script import views

urlpatterns = [
    url(r"^script/$", views.script_index, name="script_index"),
    url(r"^script/new$", views.new_script, name="new_script"),
    url(r"^script/edit/(?P<pk>\d+)$", views.edit_script, name="edit_script"),
    url(r"^script/delete/(?P<pk>\d+)$", views.delete_script, name="delete_script"),
    url(r"^safelist/$", views.safelist_index, name="safelist_index"),
    url(r"^safelist/new$", views.new_safelist, name="new_safelist"),
    url(r"^safelist/edit/(?P<pk>\d+)$", views.edit_safelist, name="edit_safelist"),
    url(
        r"^safelist/delete/(?P<pk>\d+)$", views.delete_safelist, name="delete_safelist"
    ),
    url(r"execute$", views.execute, name="execute"),
    
    # Upgrade Package URLs
    url(r"^upgrade/$", views.upgrade_package_index, name="upgrade_package_index"),
    url(r"^upgrade/new$", views.new_upgrade_package, name="new_upgrade_package"),
    url(r"^upgrade/delete/(?P<pk>\d+)$", views.delete_upgrade_package, name="delete_upgrade_package"),
]
