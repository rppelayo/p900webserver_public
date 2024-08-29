"""
Definition of urls for p900testing.
"""

from datetime import datetime
from django.conf.urls import patterns, url, include
from django.conf import settings
from django.http import HttpResponseRedirect
#from app.forms import BootstrapAuthenticationForm

# Uncomment the next lines to enable the admin:
# from django.conf.urls import include
# from django.contrib import admin
# admin.autodiscover()

urlpatterns = patterns('',
    url(r'^$', 'monitoring.views.dashboard_view', name='dashboard_view'),
    (r'^favicon.ico/$', lambda x: HttpResponseRedirect(settings.STATIC_URL+'favicon.ico')),
    (r'^users/', include('useracc.urls', namespace = 'useracc')),
    (r'^cardholder/', include('cardholder.urls', namespace = 'cardholder')),
    (r'^general/', include('general.urls', namespace = 'general')),
    (r'^hardware/', include('hardware.urls', namespace = 'hardware')),
    (r'^monitoring/', include('monitoring.urls', namespace = 'monitoring')),
    (r'^notification/', include('notification.urls', namespace = 'notification')),
    (r'^script/', include('script.urls', namespace = 'script')),
    (r'^report/', include('report.urls', namespace ='report')),
    (r'^setting/', include('setting.urls', namespace = 'setting')),
    #(r'^api/(?P<version>(v1|v2))/', include('general.urls')),
    #(r'^api/', include('general.urls')),
    (r'^api/', include('api.urls')),
    #(r'^api-auth/', include('rest_framework.urls', namespace = 'rest_framework')),
    (r'^media/(?P<path>.*)$', 'django.views.static.serve', {'document_root': settings.MEDIA_ROOT}),
    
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
)
