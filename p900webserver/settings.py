import os
from os import path
from os.path import join

PROJECT_ROOT = path.dirname(path.abspath(path.dirname(__file__)))

DEBUG = True


ALLOWED_HOSTS = ("*",)

ADMINS = ()

MANAGERS = ADMINS

AUTH_USER_MODEL = "useracc.Users"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql_psycopg2",
        "NAME": "p900db",
        "USER": "manager",
        "PASSWORD": "manager",
        "HOST": "",
        "PORT": "",
    }
}

LOGIN_URL = "/users/login"
LOGIN_EXEMPT_URLS = (r"^api/",)


TIME_ZONE = "Asia/Kuala_Lumpur"


LANGUAGE_CODE = "en-us"

SITE_ID = 1


USE_I18N = True


USE_L10N = True

USE_TZ = True


MEDIA_ROOT = path.join(PROJECT_ROOT, "media").replace("\\", "/")


MEDIA_URL = "/media/"


STATIC_ROOT = path.join(PROJECT_ROOT, "rpt_static").replace("\\", "/")

STATIC_URL = "/static/"


STATICFILES_DIRS = (join(PROJECT_ROOT, "static"),)


STATICFILES_FINDERS = (
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
)

SECRET_KEY = "n(bd1f1c%e8=_xad02x5qtfn%wgwpi492e$8_erx+d)!tpeoim"


MIDDLEWARE_CLASSES = (
    "django.middleware.common.CommonMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "middlewares.login_required.LoginRequiredMiddleware",
    "middlewares.password_change.PasswordChangeMiddleware",
)

ROOT_URLCONF = "p900webserver.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            join(PROJECT_ROOT, "templates"),
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.media",
                "hardware.context_processors.scripting_enabled",
                "hardware.context_processors.password_policy_context",
            ],
            "debug": DEBUG,
        },
    },
]


WSGI_APPLICATION = "p900webserver.wsgi.application"


PREREQ_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.sites",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.admin",
    "widget_tweaks",
]

PROJECT_APPS = [
    "cardholder",
    "general",
    "hardware",
    "monitoring",
    "notification",
    "report",
    "setting",
    "useracc",
    "script",
    "rest_framework",
    "api",
]

INSTALLED_APPS = PREREQ_APPS + PROJECT_APPS


TEST_RUNNER = "django.test.runner.DiscoverRunner"


SESSION_EXPIRE_AT_BROWSER_CLOSE = True


REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [],
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
}

FIRMWARE_UPGRADE_STORAGE_ROOT = "/root/upload/"

SCRIPT_UPLOAD_STORAGE = "/root/p900webserver/script/import/"

MAJOR_VERSION = 3
MINOR_VERSION = 0
PATCH_VERSION = 23
VERSION = f"v{MAJOR_VERSION}.{MINOR_VERSION}.{PATCH_VERSION}t57"


RUN_CODE_SH_PATH = os.path.abspath("./run_code.sh")

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": path.join(PROJECT_ROOT, "cache"),
    }
}
