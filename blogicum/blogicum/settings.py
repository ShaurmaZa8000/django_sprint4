"""
Настройки Django для проекта blogicum.

Определяет конфигурацию базы данных, приложений, шаблонов, безопасности и других параметров.
"""
from pathlib import Path

# ==============================================================================
# БАЗОВЫЕ ПУТИ
# ==============================================================================
# BASE_DIR — корневая директория проекта (где находится manage.py)
# Используется для построения путей к файлам внутри проекта
BASE_DIR = Path(__file__).resolve().parent.parent


# ==============================================================================
# БЕЗОПАСНОСТЬ И ОТЛАДКА
# ==============================================================================
# SECURITY WARNING: keep the secret key used in production secret!
# Секретный ключ для криптографической подписи (сессии, CSRF, пароли)
SECRET_KEY = 'django-insecure-p$7)&8)3a*0r$l$5rqqo!yuh0kk=#*$6z1oz7ix1)mfbdkpnf('

# SECURITY WARNING: don't run with debug turned on in production!
# DEBUG=True включает подробные страницы ошибок и автоперезагрузку при изменениях
DEBUG = True

# Список хостов/доменов, с которых разрешены запросы к сайту
ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
]


# ==============================================================================
# ПРИЛОЖЕНИЯ (INSTALLED_APPS)
# ==============================================================================
# Список приложений Django, подключенных к проекту
INSTALLED_APPS = [
    # Стандартные приложения Django
    'django.contrib.admin',       # Административная панель
    'django.contrib.auth',        # Система аутентификации
    'django.contrib.contenttypes',# Система типов контента
    'django.contrib.sessions',    # Работа с сессиями
    'django.contrib.messages',    # Система сообщений
    'django.contrib.staticfiles',# Обработка статических файлов
    # Локальные приложения проекта
    'blog.apps.BlogConfig',       # Приложение блога (посты, категории, комментарии)
    'pages.apps.PagesConfig',     # Приложение статических страниц
    # Сторонние библиотеки
    'django_bootstrap5',          # Интеграция Bootstrap 5 для стилей
]


# ==============================================================================
# MIDDLEWARE
# ==============================================================================
# Цепочка обработчиков запросов/ответов (выполняются в порядке списка)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',      # Безопасность (HTTPS, заголовки)
    'django.contrib.sessions.middleware.SessionMiddleware',# Управление сессиями
    'django.middleware.common.CommonMiddleware',          # Общие функции (редиректы, язык)
    'django.middleware.csrf.CsrfViewMiddleware',          # Защита от CSRF-атак
    'django.contrib.auth.middleware.AuthenticationMiddleware',# Аутентификация пользователей
    'django.contrib.messages.middleware.MessageMiddleware',# Обработка сообщений
    'django.middleware.clickjacking.XFrameOptionsMiddleware',# Защита от clickjacking
]

# Корневой модуль URL-конфигурации (главный файл маршрутов)
ROOT_URLCONF = 'blogicum.urls'


# ==============================================================================
# ШАБЛОНЫ (TEMPLATES)
# ==============================================================================
# Директория для глобальных шаблонов (вне приложений)
TEMPLATES_DIR = BASE_DIR / 'templates'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [TEMPLATES_DIR],           # Папки для поиска шаблонов
        'APP_DIRS': True,                  # Искать шаблоны в папках приложений
        'OPTIONS': {
            'context_processors': [        # Функции, добавляющие переменные в контекст
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Точка входа для WSGI-сервера (для продакшена)
WSGI_APPLICATION = 'blogicum.wsgi.application'


# ==============================================================================
# БАЗА ДАННЫХ
# ==============================================================================
# Используем SQLite для разработки (файл db.sqlite3 в корне проекта)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ==============================================================================
# ВАЛИДАЦИЯ ПАРОЛЕЙ
# ==============================================================================
# Правила проверки сложности паролей при регистрации/смене пароля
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


# ==============================================================================
# ИНТЕРНАЦИОНАЛИЗАЦИЯ (ЯЗЫК И ВРЕМЯ)
# ==============================================================================
LANGUAGE_CODE = 'ru-RU'  # Язык интерфейса — русский

TIME_ZONE = 'Europe/Saratov'  # Часовой пояс (Саратовское время)

USE_I18N = True  # Включить интернационализацию
USE_L10N = True  # Включить локализацию форматов чисел/дат
USE_TZ = True    # Использовать timezone-aware datetime объекты


# ==============================================================================
# СТАТИЧЕСКИЕ ФАЙЛЫ (CSS, JS, изображения)
# ==============================================================================
STATIC_URL = '/static/'  # URL префикс для статики

# Дополнительные папки со статическими файлами (кроме папок static в приложениях)
STATICFILES_DIRS = [
    BASE_DIR / 'static_dev'
]


# ==============================================================================
# НАСТРОЙКИ ПО УМОЛЧАНИЮ
# ==============================================================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'  # Тип первичного ключа по умолчанию


# ==============================================================================
# ДОПОЛНИТЕЛЬНЫЕ НАСТРОЙКИ (6-й спринт)
# ==============================================================================
# Переопределение ALLOWED_HOSTS для локальной разработки
ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
]

# Кастомная страница ошибки CSRF (403)
CSRF_FAILURE_VIEW = 'pages.views.csrf_failure'

# URL для перенаправления после успешного входа
LOGIN_REDIRECT_URL = 'blog:index'

# URL страницы входа (используется декоратором @login_required)
LOGIN_URL = 'login' 

# Директория для загружаемых пользователями файлов (медиа)
MEDIA_ROOT = BASE_DIR / 'media'

# Бэкенд электронной почты: сохранение писем в файлы (для разработки)
EMAIL_BACKEND = 'django.core.mail.backends.filebased.EmailBackend'

# Папка для сохранения отправленных писем
EMAIL_FILE_PATH = BASE_DIR / 'sent_emails'