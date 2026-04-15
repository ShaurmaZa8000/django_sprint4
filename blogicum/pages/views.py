"""
Представления для приложения pages (статические страницы).

Обрабатывает кастомные страницы ошибок HTTP (404, 403, 500).
"""
from django.shortcuts import render


def page_not_found(request, exception):
    """
    Обработчик ошибки 404 (Страница не найдена).
    
    Args:
        request: HTTP-запрос.
        exception: Информация об исключении (не используется в шаблоне).
        
    Returns:
        Рендеринг шаблона pages/404.html со статусом 404.
    """
    return render(request, 'pages/404.html', status=404)


def csrf_failure(request, reason=''):
    """
    Обработчик ошибки 403 (Доступ запрещен из-за CSRF токена).
    
    Args:
        request: HTTP-запрос.
        reason: Причина отказа (не используется в шаблоне).
        
    Returns:
        Рендеринг шаблона pages/403csrf.html со статусом 403.
    """
    return render(request, 'pages/403csrf.html', status=403) 


def server_error(request):
    """
    Обработчик ошибки 500 (Внутренняя ошибка сервера).
    
    Args:
        request: HTTP-запрос.
        
    Returns:
        Рендеринг шаблона pages/500.html со статусом 500.
    """
    return render(request, 'pages/500.html', status=500)