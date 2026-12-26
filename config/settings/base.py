"""Configurações comuns do portfólio (Django 5.2 + Wagtail 8.1).

O Wagtail roda só localmente; o site publicado é o HTML gerado por exportar_site.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = PROJECT_DIR.parent

load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY não definida. Copie .env.example para .env e preencha."
    )


# Apps

INSTALLED_APPS = [
    "core",
    "home",
    "projects",
    "blog",
    "wagtail_localize",
    "wagtail_localize.locales",  # substitui "wagtail.locales"
    "wagtail.contrib.settings",
    "wagtail.contrib.routable_page",
    "wagtail.contrib.sitemaps",
    "wagtail.embeds",
    "wagtail.sites",
    "wagtail.users",
    "wagtail.snippets",
    "wagtail.documents",
    "wagtail.images",
    "wagtail.search",
    "wagtail.admin",
    "wagtail",
    "modelcluster",
    "taggit",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "wagtail.contrib.settings.context_processors.settings",
                "core.context_processors.js_strings",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Banco (fora do Git: guarda rascunhos e o hash da senha do admin)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Idiomas: português na raiz, inglês em /en/

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True
WAGTAIL_I18N_ENABLED = True
LANGUAGES = WAGTAIL_CONTENT_LANGUAGES = [
    ("pt-br", "Português"),
    ("en", "English"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]


# Arquivos estáticos e mídias

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# Páginas com muitos blocos passam do limite padrão de 1000 campos do Django
DATA_UPLOAD_MAX_NUMBER_FIELDS = 10_000


# Wagtail

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "arthurcarvalho.me"]
WAGTAIL_SITE_NAME = "Arthur Carvalho"
WAGTAILADMIN_BASE_URL = "http://localhost:8000"

WAGTAILSEARCH_BACKENDS = {
    "default": {"BACKEND": "wagtail.search.backends.database"},
}

WAGTAILDOCS_SERVE_METHOD = "direct"  # PDF servido de /media/, exportável
WAGTAILDOCS_EXTENSIONS = ["pdf"]
WAGTAILDOCS_MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
WAGTAILIMAGES_EXTENSIONS = ["gif", "jpg", "jpeg", "png", "webp", "svg"]

WAGTAILLOCALIZE_MACHINE_TRANSLATOR = {
    "CLASS": "wagtail_localize.machine_translators.deepl.DeepLTranslator",
    "OPTIONS": {"AUTH_KEY": os.environ.get("DEEPL_AUTH_KEY", "")},
}

# URLs do site antigo (Jekyll) → endereço novo. O exportar_site grava, para cada
# uma, uma página que redireciona. Termina em "/": vira <caminho>/index.html.
_OLD_SAMPLE_POSTS = [  # posts de exemplo do tema antigo, não importados
    "how-to-undo-your-git-failure", "what-is-version-control",
    "do-not-go-gentle-into-that-good-night", "a-better-hello-world", "github-flow",
    "four-lessons-after-eleven-years-in-silicon-valley", "what-the-heck-is-a-callback",
    "clean-coding", "learn-react-js", "digital-minimalism",
]
OLD_URL_REDIRECTS = {
    "/blog.html": "/blog/",
    "/blog/tags.html": "/blog/",
    "/blog/crisp-na-pratica.html": "/blog/crisp-na-pratica/",
    **{f"/blog/{slug}.html": "/blog/" for slug in _OLD_SAMPLE_POSTS},
    "/projects.html": "/projetos/",
    "/projects/0-brawl-stars.html": "/projetos/brawl/",
    "/projects/1-all-insurance.html": "/projetos/allinsurance/",
    "/projects/2-2024-rossmann-predict.html": "/projetos/rossmann/",
    "/projects/3-zomato-company.html": "/projetos/zomato/",
    "/projects/4-wrapped-spotify.html": "/projetos/spotify/",
    "/projects/4-vvg-on-github.html": "/projetos/",
    "/projects/5-the-fabulous.html": "/projetos/",
    "/about/": "/#sobre",
    "/contact.html": "/#contato",
    "/cv.html": "/#contato",
    "/thanks.html": "/",
    "/failed.html": "/",
    "/privacy.html": "/",
    "/cookies.html": "/",
}
