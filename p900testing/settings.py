from os import path
from os.path import join

PROJECT_ROOT = path.dirname(path.abspath(path.dirname(__file__)))

DEBUG = True


ALLOWED_HOSTS = ("localhost",)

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
)

ROOT_URLCONF = "p900testing.urls"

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
            ],
            "debug": DEBUG,
        },
    },
]


WSGI_APPLICATION = "p900testing.wsgi.application"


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
    "api",
]

INSTALLED_APPS = PREREQ_APPS + PROJECT_APPS


LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"require_debug_false": {"()": "django.utils.log.RequireDebugFalse"}},
    "handlers": {
        "mail_admins": {
            "level": "ERROR",
            "filters": ["require_debug_false"],
            "class": "django.utils.log.AdminEmailHandler",
        }
    },
    "loggers": {
        "django.request": {
            "handlers": ["mail_admins"],
            "level": "ERROR",
            "propagate": True,
        },
    },
}


TEST_RUNNER = "django.test.runner.DiscoverRunner"


SESSION_EXPIRE_AT_BROWSER_CLOSE = True
