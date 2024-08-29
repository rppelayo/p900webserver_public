"""
Django settings for p900webserver project.
"""
import os
from os import path
from os.path import join

PROJECT_ROOT = path.dirname(path.abspath(path.dirname(__file__)))

DEBUG = True
#TEMPLATE_DEBUG = DEBUG

ALLOWED_HOSTS = (
    '*',
)

ADMINS = (
    # ('Your Name', 'your_email@example.com'),
)

MANAGERS = ADMINS

AUTH_USER_MODEL = 'useracc.Users'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': 'p900db',
        'USER': 'manager',
        'PASSWORD': 'manager',
        'HOST': '',
        'PORT': '',
    }
}

LOGIN_URL = '/users/login'
LOGIN_EXEMPT_URLS = (
    r'^api/',
)

# Local time zone for this installation. Choices can be found here:
# http://en.wikipedia.org/wiki/List_of_tz_zones_by_name
# although not all choices may be available on all operating systems.
# On Unix systems, a value of None will cause Django to use the same
# timezone as the operating system.
# If running in a Windows environment this must be set to the same as your
# system time zone.
TIME_ZONE = 'Asia/Kuala_Lumpur'

# Language code for this installation. All choices can be found here:
# http://www.i18nguy.com/unicode/language-identifiers.html
LANGUAGE_CODE = 'en-us'

SITE_ID = 1

# If you set this to False, Django will make some optimizations so as not
# to load the internationalization machinery.
USE_I18N = True

# If you set this to False, Django will not format dates, numbers and
# calendars according to the current locale.
USE_L10N = True

# If you set this to False, Django will not use timezone-aware datetimes.
USE_TZ = True

# Absolute filesystem path to the directory that will hold user-uploaded files.
# Example: "/home/media/media.lawrence.com/media/"
MEDIA_ROOT = path.join(PROJECT_ROOT, 'media').replace('\\', '/')

# URL that handles the media served from MEDIA_ROOT. Make sure to use a
# trailing slash.
# Examples: "http://media.lawrence.com/media/", "http://example.com/media/"
MEDIA_URL = '/media/'

# Absolute path to the directory static files should be collected to.
# Don't put anything in this directory yourself; store your static files
# in apps' "static/" subdirectories and in STATICFILES_DIRS.
# Example: "/home/media/media.lawrence.com/static/"
STATIC_ROOT = path.join(PROJECT_ROOT, 'rpt_static').replace('\\', '/')
#STATIC_ROOT = ''

# URL prefix for static files.
# Example: "http://media.lawrence.com/static/"
STATIC_URL = '/static/'

# SwampDragon settings
#SWAMP_DRAGON_CONNECTION = ('swampdragon.connections.sockjs_connection.DjangoSubscriberConnection', '/data')
#DRAGON_URL = 'http://localhost:9999/'

# Additional locations of static files
STATICFILES_DIRS = (
    join(PROJECT_ROOT, 'static'),
    # Put strings here, like "/home/html/static" or "C:/www/django/static".
    # Always use forward slashes, even on Windows.
    # Don't forget to use absolute paths, not relative paths.
)

# List of finder classes that know how to find static files in
# various locations.
STATICFILES_FINDERS = (
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
#    'django.contrib.staticfiles.finders.DefaultStorageFinder',
)

# Make this unique, and don't share it with anybody.
SECRET_KEY = 'n(bd1f1c%e8=_xad02x5qtfn%wgwpi492e$8_erx+d)!tpeoim'

# List of callables that know how to import templates from various sources.
#TEMPLATE_LOADERS = (
#    'django.template.loaders.filesystem.Loader',
#    'django.template.loaders.app_directories.Loader',
#     'django.template.loaders.eggs.Loader',
#)

MIDDLEWARE_CLASSES = (
    'django.middleware.common.CommonMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'middlewares.login_required.LoginRequiredMiddleware',
    # Uncomment the next line for simple clickjacking protection:
    # 'django.middleware.clickjacking.XFrameOptionsMiddleware',
)

ROOT_URLCONF = 'p900webserver.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            join(PROJECT_ROOT, 'templates'),
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            #'loaders': (
            #     'django.template.loaders.filesystem.Loader',
            #     'django.template.loaders.app_directories.Loader',
            #  ),
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
                'hardware.context_processors.scripting_enabled',
            ],
            'debug': DEBUG,
        },
    },
]

# Python dotted path to the WSGI application used by Django's runserver.
WSGI_APPLICATION = 'p900webserver.wsgi.application'

#TEMPLATE_DIRS = (
    #join(PROJECT_ROOT, 'templates'),
    # Put strings here, like "/home/html/django_templates" or
    # "C:/www/django/templates".
    # Always use forward slashes, even on Windows.
    # Don't forget to use absolute paths, not relative paths.
#)

PREREQ_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.sites',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Uncomment the next line to enable the admin:
    'django.contrib.admin',
    # Uncomment the next line to enable admin documentation:
    # 'django.contrib.admindocs',
    'widget_tweaks',
    #'swampdragon',
]

PROJECT_APPS = [
    'cardholder',
    'general',
    'hardware',
    'monitoring',
    'notification',
    'report',
    'setting',
    'useracc',
    'script',
    'rest_framework',
    'api',
]

INSTALLED_APPS = PREREQ_APPS + PROJECT_APPS

# A sample logging configuration. The only tangible logging
# performed by this configuration is to send an email to
# the site admins on every HTTP 500 error when DEBUG=False.
# See http://docs.djangoproject.com/en/dev/topics/logging for
# more details on how to customize your logging configuration.
#LOGGING = {
#    'version': 1,
#    'disable_existing_loggers': False,
#    #'filters': {
#    #    'require_debug_false': {
#    #        '()': 'django.utils.log.RequireDebugFalse'
#    #    }
#    #},
#    'handlers': {
#        #'mail_admins': {
#        #    'level': 'ERROR',
#        #    'filters': ['require_debug_false'],
#        #    'class': 'django.utils.log.AdminEmailHandler'
#        #},
#        'file': {
#            'level': 'DEBUG',
#            'class': 'logging.FileHandler',
#            'filename': 'debug.log'
#        }
#    },
#    'loggers': {
#        #'django.request': {
#        'django': {
#            #'handlers': ['mail_admins'],
#            'handlers': ['file'],
#            'level': 'DEBUG',
#            'propagate': True,
#        },
#    }
#}

# Specify the default test runner.
TEST_RUNNER = 'django.test.runner.DiscoverRunner'

# Remove session after browser is closed
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# API Rest Framework
# Use Django's standard `django.contrib.auth` permissions,
# or allow read-only access for unauthenticated users.
REST_FRAMEWORK = {    
    'DEFAULT_PERMISSION_CLASSES': [
        #'rest_framework.permissions.DjangoModelPermissionsOrAnonReadOnly'
        #'p900webserver.api.views.SafelistPermission',
        #'rest_framework.permissions.AllowAny'
    ],
    'TEST_REQUEST_DEFAULT_FORMAT': 'json'
}
#REST_SAFE_LIST_IPS = [
#    '127.0.0.1',
#    '192.168.0.27',
#]

# Specify path to store firmware upgrade file
FIRMWARE_UPGRADE_STORAGE_ROOT = '/root/upload'

# Specify path to store script file
SCRIPT_UPLOAD_STORAGE = '/root/p900webserver/script/import'

# Specify product version
MAJOR_VERSION = 3
MINOR_VERSION = 0
PATCH_VERSION = 23
VERSION = f'v{MAJOR_VERSION}.{MINOR_VERSION}.{PATCH_VERSION}test20240828'

#CURRENT VERSION = (0, 0, 0, 0)
#VERSION = '.'.join(str(c) for c in CURRENT_VERSION)

RUN_CODE_SH_PATH = os.path.abspath("./run_code.sh")

