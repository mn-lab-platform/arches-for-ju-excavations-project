import os
from django.core.exceptions import ImproperlyConfigured
import ast
import arches_for_excavation
from .settings import INSTALLED_APPS, TEMPLATES, STATICFILES_DIRS
from django.utils.safestring import mark_safe

def get_env_variable(var_name):
    msg = "Set the %s environment variable"
    try:
        return os.environ[var_name]
    except KeyError:
        error_msg = msg % var_name
        raise ImproperlyConfigured(error_msg)

def get_optional_env_variable(var_name):
    try:
        return os.environ[var_name]
    except KeyError:
        return None

from .settings import (
    APP_ROOT,
    INSTALLED_APPS,
    STATICFILES_DIRS,
    TEMPLATES,
    UPLOADED_FILES_DIR,
)
from . import settings as base_settings

RASTER_DATA_DIR = os.path.join(
    APP_ROOT,
    UPLOADED_FILES_DIR,
    "iiif_raster",
)
IIIF_TUS_RESULTS_DIR = "/arches_data/iiif_tus_results"

TITILER_DATA_MOUNT = "/data"

IIIF_GEOTIFF_META_DIR = os.path.join(
    APP_ROOT,
    UPLOADED_FILES_DIR,
    "iiif_geotiff_meta",
)

IIIF_RAW_DEM_DIR = os.path.join(
    APP_ROOT,
    UPLOADED_FILES_DIR,
    "iiif_raw_dem",
)
MODE = get_env_variable("DJANGO_MODE")
DEBUG = ast.literal_eval(get_env_variable("DJANGO_DEBUG"))
# The frontend is rebuilt inside the running container. Keep webpack-loader
# from serving a stale webpack-stats.json after a new build and collectstatic.
WEBPACK_LOADER = {
    name: {**config, "CACHE": False}
    for name, config in base_settings.WEBPACK_LOADER.items()
}
DEPLOY_HOST = get_env_variable("DEPLOY_HOST")
DOMAIN_NAMES = get_env_variable("DOMAIN_NAMES").split()
is_localhost = any(host in ['localhost', '127.0.0.1', '0.0.0.0'] for host in DOMAIN_NAMES)
APP_NAME = get_env_variable("ARCHES_PROJECT")
TIME_ZONE = get_optional_env_variable("TZ") or "Europe/Warsaw"
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    if not is_localhost:
        SESSION_COOKIE_SECURE = True
        CSRF_COOKIE_SECURE = True
    
    CSRF_TRUSTED_ORIGINS = [
        f"https://{DEPLOY_HOST}",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost",
        "http://127.0.0.1",
    ]

APP_DIR = os.path.dirname(arches_for_excavation.__file__)
WRAPPER_MEDIA_DIR = os.path.join(os.path.dirname(__file__), 'media')

TEMPLATES[0]['DIRS'] = [os.path.join(APP_DIR, 'templates')] + list(TEMPLATES[0]['DIRS'])
STATICFILES_DIRS = [WRAPPER_MEDIA_DIR, os.path.join(APP_DIR, 'media')] + list(STATICFILES_DIRS)

# Extension templates must take precedence over Arches core templates.
# Reposition bundled apps as well because Arches 8.2 project templates may
# already contain them.
_extension_apps = (
    'arches_for_excavation',
    'rest_framework',
    # 'arches_resource_sets',
    # 'arches_search',
    # 'arches_modular_reports',
    # 'arches.extensions.querysets',
    # 'arches.extensions.vue_components',
    # 'arches.extensions.controlled_lists',
)
INSTALLED_APPS = tuple(app for app in INSTALLED_APPS if app not in _extension_apps)
_core_app_index = INSTALLED_APPS.index('arches.app')
INSTALLED_APPS = (
    INSTALLED_APPS[:_core_app_index]
    + _extension_apps
    + INSTALLED_APPS[_core_app_index:]
)

CUSTOM_PROCESSOR = 'arches_for_excavation.context_processors.custom_context'
if CUSTOM_PROCESSOR not in TEMPLATES[0]['OPTIONS']['context_processors']:
    TEMPLATES[0]['OPTIONS']['context_processors'].append(CUSTOM_PROCESSOR)

DATABASES = {
    "default": {
        "ENGINE": "django.contrib.gis.db.backends.postgis",
        "NAME": get_env_variable("PGDBNAME"),
        "USER": get_env_variable("PGUSERNAME"),
        "PASSWORD": get_env_variable("PGPASSWORD"),
        "HOST": get_env_variable("PGHOST"),
        "PORT": get_env_variable("PGPORT"),
        "POSTGIS_TEMPLATE": "template_postgis",
    }
}

ARCHES_NAMESPACE_FOR_DATA_EXPORT = get_optional_env_variable("ARCHES_EXPORT_NAMESPACE") or get_env_variable("ARCHES_NAMESPACE")

CACHES = {
    **base_settings.CACHES,
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://arches_redis:6379/1",
    },
    "user_permission": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "user_permission_cache",
    },
}

CELERY_BROKER_URL = "redis://@arches_redis:6379/0"

ELASTICSEARCH_HTTP_PORT = get_env_variable("ESPORT")
ELASTICSEARCH_HOSTS = [
    {
        "scheme": "http", 
        "host": get_env_variable("ESHOST"), 
        "port": int(ELASTICSEARCH_HTTP_PORT),
    }
]

USER_ELASTICSEARCH_PREFIX = get_optional_env_variable("ELASTICSEARCH_PREFIX")
if USER_ELASTICSEARCH_PREFIX:
    ELASTICSEARCH_PREFIX = USER_ELASTICSEARCH_PREFIX

ALLOWED_HOSTS = list(dict.fromkeys([*DOMAIN_NAMES, "arches"]))

USER_SECRET_KEY = get_optional_env_variable("DJANGO_SECRET_KEY")
if USER_SECRET_KEY:
    SECRET_KEY = USER_SECRET_KEY

STATIC_ROOT = "/static_root"

# arches-search expects this setting during its bulk reindex command.
INDEX_BATCH_SIZE = 2000

# The Vue map reads its styles from BASEMAPS, independently of map_layers in
# the database. Keep a public basemap available even when uploaded rasters are
# absent from a database-only restore.
BASEMAPS = [
    {
        "name": "carto-voyager",
        "title": "Streets",
        "url": "https://basemaps.cartocdn.com/gl/voyager-gl-style/style.json",
        "addtomap": True,
    }
]
PUBLIC_SERVER_ADDRESS = (
    get_optional_env_variable("PUBLIC_SERVER_ADDRESS") or f"https://{DEPLOY_HOST}/"
).rstrip("/") + "/"

LANGUAGE_CODE = 'en'
LANGUAGES = [
    ('en', ('English')),
    ('ar', ('Arabic')),
    ('he', ('Hebrew')),
]
SHOW_LANGUAGE_SWITCH = False

APP_TITLE = get_optional_env_variable("APP_TITLE") or "Arches for JU Excavation"
_DOMAIN_URL = f"https://{DEPLOY_HOST}"

# DEFAULT_FROM_EMAIL = get_optional_env_variable("DEFAULT_FROM_EMAIL") or "xxxx@xxx.com"
# MAILERS = {
#     **getattr(base_settings, "MAILERS", {}),
#     "default": {
#         "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
#         "OPTIONS": {
#             "host": get_optional_env_variable("EMAIL_HOST") or "smtp.gmail.com",
#             "port": int(get_optional_env_variable("EMAIL_PORT") or "587"),
#             "username": get_optional_env_variable("EMAIL_HOST_USER") or "xxxx@xxx.com",
#             "password": get_optional_env_variable("EMAIL_PASSWORD") or "xxxx",
#             "use_tls": (get_optional_env_variable("EMAIL_USE_TLS") or "false").lower()
#             in ("true", "1", "t"),
#             "use_ssl": (get_optional_env_variable("EMAIL_USE_SSL") or "false").lower()
#             in ("true", "1", "t"),
#         },
#     },
# }

# EXTRA_EMAIL_CONTEXT = {
#     "salutation": "Hi",
#     "expiration": '24 hours',
#     "arches_project_name": APP_TITLE,
#     "greeting": mark_safe("""
#         Thanks for signing up to the <strong><a href="https://www.archesproject.org/" style="color:#0070d2; text-decoration:underline;">Arches</a></strong> instance created as part of the
#         <strong><a href="https://mare.id.uj.edu.pl/pl" style="color:#0070d2; text-decoration:underline;">Mare Nostrum Lab</a></strong>, a project of the
#         <strong>Institute of Archaeology at Jagiellonian University</strong>.
#         All you need to do is confirm your email address by clicking the button below and we are good to go. 🏛️
#     """),
#     "button_text": "Confirm",
#     "domain_url": _DOMAIN_URL,
#     "footer_strong_text": mark_safe("Institute of Archaeology &bull; Jagiellonian University"),
#     "footer_additional_text": mark_safe("Gołębia 11 &middot; 31-007 Kraków &middot; Poland"),
#     "email_header_image_url": 'img/email/default/email_header.png',
#     "email_footer_image_url": 'img/email/default/email_footer.png'
# }

LANDING_IMAGE_SLIDES_CONFIG = [
    {
        "caption": "Arches for JU Excavations - To edit this caption, image and attribution, please check the manual.",
        "image_attribution": "Collegium Novum. Photo by Swifteye"
    },
    {
        "caption": "Arches for JU Excavations - To edit this caption, image and attribution, please check the manual.",
        "image_attribution": "Assembly Hall, Collegium Novum. Photo by Anna Wojnar"
    },
    {
        "caption": "Arches for JU Excavations - To edit this caption, image and attribution, please check the manual.",
        "image_attribution": "Main Square, Kraków. Photo by Swifteye"
    }
]

EXTERNAL_OAUTH_CONFIGURATION = {
    "default_user_groups": ["Resource Editor", "Plugin Access"],
    "user_domains": ["gmail.com", "uj.edu.pl", "pw.edu.pl", "pwr.edu.pl"],
    "uid_claim": "preferred_username",
    "app_id": "afJUe-dev",
    "app_secret": get_optional_env_variable("KEYCLOAK_SECRET"),
    "scopes": ["openid", "profile", "email"],
    "authorization_endpoint": "https://login.mn.cenagis.edu.pl/realms/marenostrum/protocol/openid-connect/auth",
    "token_endpoint": "https://login.mn.cenagis.edu.pl/realms/marenostrum/protocol/openid-connect/token",
    "jwks_uri": "https://login.mn.cenagis.edu.pl/realms/marenostrum/protocol/openid-connect/certs",
    "validate_id_token": True
}
