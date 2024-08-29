"""
Definition of urls for p900webserver.
"""

from datetime import datetime
from django.conf.urls import include, url
from django.conf import settings
from django.http import HttpResponseRedirect
from django import views as django_views
from monitoring import views as monitoring_views
from setting import views as setting_views
#from app.forms import BootstrapAuthenticationForm
from django.conf.urls.static import static

# Uncomment the next lines to enable the admin:
# from django.conf.urls import include
# from django.contrib import admin
# admin.autodiscover()

urlpatterns = [
    url(r'^$', monitoring_views.dashboard_view, name='dashboard_view'),
    url(r'^favicon.ico/$', lambda x: HttpResponseRedirect(settings.STATIC_URL+'favicon.ico')),
    url(r'^users/', include('useracc.urls', namespace = 'useracc')),
    url(r'^cardholder/', include('cardholder.urls', namespace = 'cardholder')),
    url(r'^general/', include('general.urls', namespace = 'general')),
    url(r'^hardware/', include('hardware.urls', namespace = 'hardware')),
    url(r'^monitoring/', include('monitoring.urls', namespace = 'monitoring')),
    url(r'^notification/', include('notification.urls', namespace = 'notification')),
    url(r'^script/', include('script.urls', namespace = 'script')),
    url(r'^report/', include('report.urls', namespace ='report')),
    url(r'^setting/', include('setting.urls', namespace = 'setting')),
    url(
        r"^photo-event/configuration/",
        setting_views.cardholder_photo_event_index,
        name="cardholder_photo_event_index",
    ),
    url(
        r"^lift-integration/configuration/",
        setting_views.lift_integration_index,
        name="lift_integration_index",
    ),
    #url(r'^api/(?P<version>(v1|v2))/', include('general.urls')),
    #url(r'^api/', include('general.urls')),
    url(r'^api/', include('api.urls')),
    #url(r'^api-auth/', include('rest_framework.urls', namespace = 'rest_framework')),
    #url(r'^media/(?P<path>.*)$', django_views.static.serve, {'document_root': settings.MEDIA_ROOT}),
    
    
    # Examples:
    #url(r'^$', 'app.views.home', name='home'),
    #url(r'^contact$', 'app.views.contact', name='contact'),
    #url(r'^about', 'app.views.about', name='about'),
    #url(r'^login/$',
    #    'django.contrib.auth.views.login',
    #    {
    #        'template_name': 'app/login.html',
    #        'authentication_form': BootstrapAuthenticationForm,
    #        'extra_context':
    #        {
    #            'title':'Log in',
    #            'year':datetime.now().year,
    #        }
    #    },
    #    name='login'),
    #url(r'^logout$',
    #    'django.contrib.auth.views.logout',
    #    {
    #        'next_page': '/',
    #    },
    #    name='logout'),

    # Uncomment the admin/doc line below to enable admin documentation:
    # url(r'^admin/doc/', include('django.contrib.admindocs.urls')),

    # Uncomment the next line to enable the admin:
    # url(r'^admin/', include(admin.site.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
