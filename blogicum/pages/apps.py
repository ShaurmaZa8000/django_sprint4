"""
Конфигурация приложения Django для статических страниц (pages).

Определяет метаданные приложения и настройки по умолчанию.
"""
from django.apps import AppConfig


class PagesConfig(AppConfig):
    """
    Класс конфигурации приложения pages.
    
    Указывает Django использовать BigAutoField для первичных ключей по умолчанию.
    """
    # Тип поля по умолчанию для автоинкрементных первичных ключей (64-bit integer)
    default_auto_field = 'django.db.models.BigAutoField'
    # Путь к приложению в структуре проекта
    name = 'pages'
