"""
URL-маршруты для приложения pages (статические страницы).

Использует универсальные представления TemplateView для отображения статических HTML-шаблонов.
"""
from django.urls import path
# Универсальное представление для отображения шаблона без логики Python
from django.views.generic import TemplateView

# Пространство имен приложения
app_name = 'pages'

urlpatterns = [
    # Страница "О проекте" (/pages/about/)
    # as_view() преобразует класс в функцию представления
    path('about/', TemplateView.as_view(template_name='pages/about.html'), name='about'),
    
    # Страница "Правила проекта" (/pages/rules/)
    path('rules/', TemplateView.as_view(template_name="pages/rules.html"), name='rules'),
]