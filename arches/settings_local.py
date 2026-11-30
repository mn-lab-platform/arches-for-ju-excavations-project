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

if 'arches_for_excavation' not in INSTALLED_APPS:
    INSTALLED_APPS += ('arches_for_excavation',)

ES_MAPPING_MODIFIER_CLASSES = [
    'arches_for_excavation.search.es_mapping_modifier.RelatedResourceNameModifier',
]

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

LANGUAGE_CODE = 'en'
LANGUAGES = [
    ('en', ('English')),
    ('ar', ('Arabic')),
    ('he', ('Hebrew')),
]
SHOW_LANGUAGE_SWITCH = False

APP_TITLE = get_optional_env_variable("APP_TITLE") or "Arches for JU Excavation"
_DOMAIN_URL = f"https://{DEPLOY_HOST}"

DEFAULT_FROM_EMAIL = get_optional_env_variable("DEFAULT_FROM_EMAIL") or "xxxx@xxx.com"
EMAIL_USE_TLS = get_optional_env_variable("EMAIL_USE_TLS") or "false"
EMAIL_USE_TLS = EMAIL_USE_TLS.lower() in ['true', '1', 't']
EMAIL_USE_SSL = get_optional_env_variable("EMAIL_USE_SSL") or "false"
EMAIL_USE_SSL = EMAIL_USE_SSL.lower() in ['true', '1', 't']
EMAIL_HOST = get_optional_env_variable("EMAIL_HOST") or 'smtp.gmail.com'
EMAIL_HOST_USER = get_optional_env_variable("EMAIL_HOST_USER") or "xxxx@xxx.com"
EMAIL_HOST_PASSWORD = get_optional_env_variable("EMAIL_PASSWORD") or "xxxx"
EMAIL_PORT = int(get_optional_env_variable("EMAIL_PORT") or "587")

EXTRA_EMAIL_CONTEXT = {
    "salutation": "Hi", 
    "expiration": '24 hours', 
    "arches_project_name": APP_TITLE,
    "greeting": mark_safe("""
        Thanks for signing up to the <strong><a href="https://www.archesproject.org/" style="color:#0070d2; text-decoration:underline;">Arches</a></strong> instance created as part of the 
        <strong><a href="https://mare.id.uj.edu.pl/pl" style="color:#0070d2; text-decoration:underline;">Mare Nostrum Lab</a></strong>, a project of the 
        <strong>Institute of Archaeology at Jagiellonian University</strong>. 
        All you need to do is confirm your email address by clicking the button below and we are good to go. 🏛️
    """),
    "button_text": "Confirm",
    "domain_url": _DOMAIN_URL,
    "footer_strong_text": mark_safe("Institute of Archaeology &bull; Jagiellonian University"),
    "footer_additional_text": mark_safe("Gołębia 11 &middot; 31-007 Kraków &middot; Poland"),
    "email_header_image_url": 'img/email/default/email_header.png',
    "email_footer_image_url": 'img/email/default/email_footer.png'
}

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

enable_external_oauth = get_optional_env_variable("ENABLE_EXTERNAL_OAUTH") or "false"
enable_external_oauth = enable_external_oauth.lower() in ['true', '1', 't']

if enable_external_oauth:
    EXTERNAL_OAUTH_CONFIGURATION = {
        "default_user_groups": ["Resource Viewer"],
        "user_domains": ["gmail.com", "uj.edu.pl", "pw.edu.pl", "pwr.edu.pl"],
        "uid_claim": "preferred_username",
        "app_id": "afJUe-dev",
        "app_secret": get_optional_env_variable("EXTERNAL_OAUTH_SECRET"),
        "scopes": ["openid", "profile", "email"],
        "validate_id_token": True,
        "oidc_discovery_url": "https://login.mn.cenagis.edu.pl/realms/marenostrum/.well-known/openid-configuration"
    }
    SESSION_COOKIE_SAMESITE = "Lax"

RESOURCE_GRAPH_IDS = {
    "arches_system_settings": "ff623370-fa12-11e6-b98b-6c4008b05c4c",
    "annotation": "d1894fdd-41b3-44d3-aebb-ab44999f881e",
    "architectural_detail": "55b6e26e-2da2-44a2-bacd-744c38114a4d",
    "building": "e2ebfc06-2cdc-422f-87cc-8f7a2b0bab3d",
    "building_part": "5d496904-7da4-4f0d-9f49-02c4701c76f0",
    "context": "2c536779-d3e6-43ef-bc0c-cd4d97dc8c6c",
    "coordinate_system": "855343ec-9d7c-4947-970c-e80b6cfacc4f",
    "digital_resource_3d": "039f5a45-82e2-4597-8609-d24c758bfd59",
    "digital_resource_iiif": "f1b9e37a-c3ba-4c26-a797-7f16302c031c",
    "pottery_collection": "32a4c0b9-ab8c-47a0-a42f-99cd3ad392fe",
    "pottery_record_amphorae": "c09880b6-f404-4747-8038-a53938093437",
    "pottery_record_kitchen_ware": "9a8bf6db-3e28-4528-81b6-d394f9e72cc7",
    "pottery_record_lamps": "61b403ae-906c-4cba-ab64-8393c91561d1",
    "pottery_record_plain_ware": "08c52b0f-c734-455b-aaef-e2f70ddae793",
    "pottery_record_storage_vessels": "aeeea75c-9251-45fe-9fa6-85e5153e9091",
    "pottery_record_table_ware": "124255a2-f11d-4a52-94f4-a06b791c4a60",
    "special_find": "ac939663-80ce-43df-967d-42def45ef333",
    "trench": "cc91f1ff-6ea8-422c-be14-b818660f66f8",
    "plaster": "dd421693-b73d-11eb-96c4-020063fe0012",
    "study_of_the_city": "2f89fd4f-7263-11ec-a163-020018630001",
    "urban_layout": "768e5c1b-d292-11eb-b45b-020063fe0012",
}

resource_viewer_group_id = 13
resource_editor_group_id = 2

PERMISSION_FRAMEWORK = "arches_default_deny.ArchesDefaultDenyPermissionFramework"
PERMISSION_DEFAULTS = {
    graph_id: [
        {
            "id": resource_viewer_group_id,
            "type": "group",
            "permissions": ["view_resourceinstance"],
        },
        {
            "id": resource_editor_group_id,
            "type": "group",
            "permissions": ["view_resourceinstance", "change_resourceinstance", "delete_resourceinstance"],
        }
    ]
    for graph_id in RESOURCE_GRAPH_IDS.values()
}
