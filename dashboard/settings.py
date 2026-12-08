import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    raise RuntimeError("Set DJANGO_SECRET_KEY in the environment.")
ALLOWED_HOSTS = [
    x.strip()
    for x in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1" if DEBUG else ""
    ).split(",")
    if x.strip()
]
CSRF_TRUSTED_ORIGINS = [
    x.strip()
    for x in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",")
    if x.strip()
]
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.orcid",
    "accounts",
]
DASHBOARD_UPLOADS_ENABLED = os.environ.get("DASHBOARD_UPLOADS_ENABLED", "1") == "1"
DASHBOARD_MODULES = []
DASHBOARD_OMERO_ENABLED = os.environ.get("DASHBOARD_OMERO_ENABLED", "1") == "1"
DASHBOARD_OMERO_BILLING_ENABLED = (
    os.environ.get("DASHBOARD_OMERO_BILLING_ENABLED", "1") == "1"
)
DASHBOARD_TICKETS_ENABLED = os.environ.get("DASHBOARD_TICKETS_ENABLED", "1") == "1"
DASHBOARD_METROLOGY_ENABLED = os.environ.get("DASHBOARD_METROLOGY_ENABLED", "0") == "1"
DASHBOARD_COMPUTE_ENABLED = os.environ.get("DASHBOARD_COMPUTE_ENABLED", "0") == "1"
DASHBOARD_HIVE_ENABLED = os.environ.get("DASHBOARD_HIVE_ENABLED", "0") == "1"

DASHBOARD_METROLOGY_OMERO_URLS = {}
if os.environ.get("METROLOGY_OMERO_WEB_URL"):
    DASHBOARD_METROLOGY_OMERO_URLS[
        os.environ.get("METROLOGY_OMERO_SOURCE", "core-omero-test")
    ] = os.environ["METROLOGY_OMERO_WEB_URL"]
if DASHBOARD_UPLOADS_ENABLED:
    INSTALLED_APPS.append("upload_stats")
    DASHBOARD_MODULES.append("upload_stats.dashboard_module.module")
if DASHBOARD_OMERO_ENABLED:
    INSTALLED_APPS.append("omero_filesets")
    DASHBOARD_MODULES.append("omero_filesets.dashboard_module.module")
if DASHBOARD_TICKETS_ENABLED:
    INSTALLED_APPS.append("dashboard_tickets")
    DASHBOARD_MODULES.append("dashboard_tickets.dashboard_module.module")
if DASHBOARD_METROLOGY_ENABLED:
    INSTALLED_APPS.append("dashboard_metrology")
    DASHBOARD_MODULES.append("dashboard_metrology.dashboard_module.module")
if DASHBOARD_COMPUTE_ENABLED:
    INSTALLED_APPS.append("dashboard_compute")
    DASHBOARD_MODULES.append("dashboard_compute.dashboard_module.module")
if DASHBOARD_HIVE_ENABLED:
    INSTALLED_APPS.append("dashboard_hive")


# The registry owns its tables and uses the dashboard's configured users/session.
DASHBOARD_GRIDS_ENABLED = os.environ.get("DASHBOARD_GRIDS_ENABLED", "0") == "1"
CCI_GRIDS_DASHBOARD = DASHBOARD_GRIDS_ENABLED
if DASHBOARD_GRIDS_ENABLED:
    INSTALLED_APPS.append("cci_grids.apps.RegistryConfig")
    DASHBOARD_MODULES.append("cci_grids.dashboard_module.module")

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]
ROOT_URLCONF = "dashboard.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
if DASHBOARD_OMERO_ENABLED:
    TEMPLATES[0]["OPTIONS"]["context_processors"].append(
        "omero_filesets.context.billing_context"
    )
WSGI_APPLICATION = "dashboard.wsgi.application"
AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]
ACCOUNT_ADAPTER = "accounts.adapters.AccountAdapter"
SOCIALACCOUNT_ADAPTER = "accounts.adapters.SocialAdapter"
ACCOUNT_LOGIN_METHODS = {"username"}
ACCOUNT_SIGNUP_FIELDS = ["username*"]
SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION = False
SOCIALACCOUNT_STORE_TOKENS = False
SOCIALACCOUNT_PROVIDERS = {
    "orcid": {
        "BASE_DOMAIN": "orcid.org"
        if os.environ.get("ORCID_ENVIRONMENT") == "production"
        else "sandbox.orcid.org",
        "APP": {
            "client_id": os.environ.get("ORCID_CLIENT_ID", ""),
            "secret": os.environ.get("ORCID_CLIENT_SECRET", ""),
            "key": "",
        },
    }
}
LOGIN_URL = "/"
LOGIN_REDIRECT_URL = "/"
ACCOUNT_LOGOUT_REDIRECT_URL = "/"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_REDIRECT_EXEMPT = [r"^health/(?:live|ready)/$"]
# Enable only when the ingress strips client-supplied headers and sets this itself.
if os.environ.get("DJANGO_TRUST_PROXY_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_AGE = 8 * 60 * 60
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
if os.environ.get("PGHOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "HOST": os.environ["PGHOST"],
            "PORT": os.environ.get("PGPORT", "5432"),
            "NAME": os.environ.get("PGDATABASE", ""),
            "USER": os.environ.get("PGUSER", ""),
            "PASSWORD": os.environ.get("PGPASSWORD", ""),
            "CONN_MAX_AGE": 0,
        }
    }
elif DEBUG:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise RuntimeError("PostgreSQL PGHOST is required outside local debug mode.")
