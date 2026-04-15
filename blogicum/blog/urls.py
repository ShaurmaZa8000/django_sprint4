"""
URL-маршруты для приложения blog.

Определяет связь между URL-адресами и функциями представлений (views).
Включает маршруты для постов, комментариев, профиля пользователя и категорий.
"""
from django.urls import path

# Импортируем все функции представлений из файла views.py в текущем приложении
from . import views

# Пространство имен приложения
# Позволяет однозначно идентифицировать URL в шаблонах: {% url 'blog:index' %}
app_name = 'blog'

urlpatterns = [
    # Главная страница блога (список всех опубликованных постов)
    path('', views.index, name='index'),
    
    # Страница отдельного поста
    # <int:post_id> — динамический параметр: целое число, передается как post_id в view
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    
    # Страница создания нового поста (доступна только авторизованным)
    path('posts/create/', views.create_post, name='create_post'),
    
    # Страница редактирования поста
    path('posts/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    
    # Страница удаления поста
    path('posts/<int:post_id>/delete/', views.delete_post, name='delete_post'),

    # Добавление комментария к посту
    path('posts/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    
    # Редактирование комментария
    path('posts/<int:post_id>/edit_comment/<int:comment_id>/', views.edit_comment, name='edit_comment'),
    
    # Удаление комментария
    path('posts/<int:post_id>/delete_comment/<int:comment_id>/', views.delete_comment, name='delete_comment'),

    # Страница профиля пользователя
    # <str:username> — строка с именем пользователя
    path('profile/<str:username>/', views.profile, name='profile'),
    
    # Страница редактирования своего профиля
    path('profile_edit/', views.edit_profile, name='edit_profile'),

    # Страница постов определенной категории
    # <slug:category_slug> — slug (латиница, цифры, дефисы, подчеркивания)
    path('category/<slug:category_slug>/',
         views.category_posts, name='category_posts'),
]
