from os import environ
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

DEBUG = environ.get('DJANGO_DEBUG', '1') == '1'
SECRET_KEY = environ.get('DJANGO_SECRET_KEY') or (
    'django-insecure-local-demo-only' if DEBUG else environ['DJANGO_SECRET_KEY']
)
ALLOWED_HOSTS = environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third party apps
    'corsheaders',
    'rest_framework',
    'drf_spectacular_sidecar',
    # Local apps
    'pedidos',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

if environ.get('POSTGRES_DB'):
    database = {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': environ['POSTGRES_DB'],
        'USER': environ['POSTGRES_USER'],
        'PASSWORD': environ.get('POSTGRES_PASSWORD', ''),
        'HOST': environ.get('POSTGRES_HOST', 'localhost'),
        'PORT': environ.get('POSTGRES_PORT', '5432'),
    }
else:
    database = {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}

DATABASES = {'default': database}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'es-pe'
TIME_ZONE = 'America/Lima'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': None,
}

CORS_ALLOWED_ORIGINS = environ.get(
    'DJANGO_FRONTEND_ORIGINS', 'http://localhost:5173,http://127.0.0.1:5173',
).split(',')

INTEGRACION_SIMULADA = environ.get('INTEGRACION_SIMULADA', '1' if DEBUG else '0') == '1'

# El proxy de desarrollo conserva el origen del navegador en solicitudes POST.
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in environ.get(
        'DJANGO_CSRF_TRUSTED_ORIGINS',
        ','.join(CORS_ALLOWED_ORIGINS) if DEBUG else '',
    ).split(',')
    if origin.strip()
]

# Contingencias locales reproducibles. Los adaptadores externos requieren contrato.
INTEGRACION_DEMO_INDISPONIBLES = frozenset(
    servicio.strip().lower()
    for servicio in environ.get('INTEGRACION_DEMO_INDISPONIBLES', '').split(',')
    if servicio.strip()
)
INTEGRACION_DEMO_RECHAZAR_COBRO = environ.get('INTEGRACION_DEMO_RECHAZAR_COBRO', '0') == '1'
