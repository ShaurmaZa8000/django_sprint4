"""
Представления (views) для приложения блога.

Обрабатывает HTTP-запросы и возвращает ответы: отображает посты, категории, профили,
а также обрабатывает создание, редактирование и удаление контента.
"""
from django.shortcuts import get_object_or_404, render, redirect
# Импорт моделей данных
from blog.models import Post, Category, Comment
# Исключение для генерации ошибки 404
from django.http import Http404
from datetime import datetime as dati
import pytz

# ==============================================================================
# ИМПОРТЫ ДЛЯ РАСШИРЕННОГО ФУНКЦИОНАЛА (6-й спринт)
# ==============================================================================
# Получение модели пользователя (лучшая практика вместо прямого импорта User)
from django.contrib.auth import get_user_model
# Импорт всех форм из локального файла forms.py
from .forms import *
# Утилита для получения URL по имени (используется в redirect)
from django.urls import reverse_lazy
# Класс для постраничной навигации (пагинации)
from django.core.paginator import Paginator
# Декоратор для ограничения доступа только авторизованным пользователям
from django.contrib.auth.decorators import login_required
# Агрегатная функция для подсчета количества связанных объектов (комментариев)
from django.db.models import Count

User = get_user_model()
# Константа: количество постов на одной странице пагинатора
PAGINATOR_PAGES_COUNT = 10


def is_public(query_set):
    """
    Фильтрует queryset, оставляя только опубликованные посты 
    в опубликованных категориях.
    
    Args:
        query_set: Исходный набор записей Post.
        
    Returns:
        Отфильтрованный queryset только с видимыми пользователю постами.
    """
    return query_set.filter(
        is_published__exact=True, 
        category__is_published__exact=True
    )


def comment_calc(query_set):
    """
    Аннотирует queryset, добавляя поле comment_count с количеством комментариев к каждому посту.
    
    Оптимизирует базу данных, избегая N+1 запросов при выводе количества комментариев.
    
    Args:
        query_set: Исходный набор записей Post.
        
    Returns:
        queryset с дополнительным полем comment_count.
    """
    return query_set.annotate(
        comment_count=Count('comments')
    )


def get_paginator(request, query_set):
    """
    Создает объект пагинатора для переданного queryset и возвращает запрошенную страницу.
    
    Args:
        request: HTTP-запрос (для получения параметра ?page=).
        query_set: Набор записей для разбиения на страницы.
        
    Returns:
        Страницу с объектами для текущей страницы.
    """
    paginator = Paginator(query_set, PAGINATOR_PAGES_COUNT)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def date_filter(query_set):
    """
    Фильтрует посты: оставляет только те, у которых дата публикации прошла.
    
    Сортирует по убыванию даты публикации (сначала новые).
    
    Args:
        query_set: Исходный набор записей Post.
        
    Returns:
        Отфильтрованный и отсортированный queryset.
    """
    return query_set.filter(pub_date__lte=dati.now()).order_by('-pub_date')


def index(request):
    """
    Главная страница блога.
    
    Отображает список всех опубликованных постов с пагинацией.
    """
    # Цепочка вызовов утилит для подготовки данных:
    # 1. Выбираем все посты с связанными данными (category, location, author) - select_related оптимизирует SQL.
    # 2. is_public(...) - оставляем только видимые.
    # 3. comment_calc(...) - считаем комментарии.
    # 4. date_filter(...) - убираем будущие посты и сортируем.
    post_list = date_filter(
        comment_calc(
            is_public(
                Post.objects.select_related('category', 'location', 'author')
            )
        )
    )
    
    # Пагинация списка постов
    post_list_pag = get_paginator(request, post_list)
    
    # Контекст для шаблона
    context = {'page_obj': post_list_pag}
    
    # Рендеринг шаблона blog/index.html
    return render(request, 'blog/index.html', context)


@login_required  # Доступ только для авторизованных пользователей
def post_detail(request, post_id):
    """
    Страница отдельного поста.
    
    Отображает полный текст поста, комментарии и форму для добавления комментария.
    Если пользователь не автор — проверяет публикацию поста.
    """
    # Пытаемся получить пост по ID (или 404)
    post = get_object_or_404(Post, id=post_id)
    
    # Проверка прав доступа:
    # Если текущий пользователь НЕ автор поста, применяем строгие фильтры
    # (опубликовано, категория опубликована, дата прошла).
    if request.user != post.author:
        post = get_object_or_404(
            Post,
            id=post_id,
            is_published=True,
            category__is_published=True,
            pub_date__lte=dati.now()
        )
    
    # Форма для добавления комментария (заполняется данными POST или пустая)
    form = CommentForm(request.POST or None)
    
    # Получаем все комментарии к этому посту с данными авторов
    comments = Comment.objects.select_related('author').filter(post=post)
    
    context = {
        'post': post,
        'form': form,
        'comments': comments
    }
    return render(request, 'blog/detail.html', context)


#@login_required  # Закомментировано: категории могут видеть все (или только авторизованные, если раскомментировать)
def category_posts(request, category_slug):
    """
    Страница постов определенной категории.
    
    Отображает список опубликованных постов из указанной категории.
    """
    # Получаем категорию по слагу
    category = get_object_or_404(Category, slug__exact=category_slug)
    
    # Если категория не опубликована — ошибка 404
    if not category.is_published:
        raise Http404()
        
    # Формируем список постов этой категории (аналогично главной странице)
    post_list = date_filter(
        comment_calc(
            is_public(category.post.all()) # Берем все посты из этой категории
        )
    )
    
    post_list_pag = get_paginator(request, post_list)
    
    context = {
        'page_obj': post_list_pag,
        'category': category # Передаем объект категории в шаблон (для заголовка)
    }
    return render(request, 'blog/category.html', context)


@login_required
def create_post(request):
    """
    Страница создания нового поста.
    
    Доступна только авторизованным пользователям.
    Автор поста устанавливается автоматически из текущего пользователя.
    """
    # Создаем форму, привязывая данные POST и файлы (для картинки поста)
    form = CreatePostForm(request.POST or None, files=request.FILES or None)
    context = {'form': form}
    
    if form.is_valid():
        # Сохраняем пост, но не в БД сразу (commit=False), чтобы добавить автора
        post = form.save(commit=False)
        post.author = request.user # Автор — текущий пользователь
        form.save() # Теперь сохраняем в БД
        
        # Редирект на профиль автора
        username = request.user.username
        return redirect('blog:profile', username=username)
        
    return render(request, 'blog/create.html', context)


@login_required
def edit_post(request, post_id):
    """
    Страница редактирования поста.
    
    Доступна только автору поста.
    Включает хак с часовым поясом для корректного отображения даты в форме.
    """
    post = get_object_or_404(Post, id=post_id)
    
    # Хак с часовым поясом для корректного отображения даты в форме (datetime-local input)
    date = post.pub_date
    tz_our = pytz.timezone('Europe/Saratov') # Специфичный часовой пояс
    post.pub_date = date.astimezone(tz_our).strftime('%Y-%m-%dT%H:%M')
    
    # Проверка: редактировать может только автор
    if request.user != post.author:
        return redirect('blog:post_detail', post_id)
        
    # Форма заполняется данными существующего поста (instance=post)
    form = CreatePostForm(request.POST or None, instance=post)
    
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
        
    context = {'form': form}
    return render(request, 'blog/create.html', context) # Тот же шаблон, что и для создания


@login_required
def delete_post(request, post_id):
    """
    Страница удаления поста.
    
    Доступна только автору поста.
    Требует подтверждения через POST-запрос.
    """
    post = get_object_or_404(Post, id=post_id)
    
    # Удалять может только автор
    if request.user != post.author:
        return redirect('blog:post_detail', post_id)
        
    form = CreatePostForm(request.POST or None, instance=post)
    
    # Если метод POST (форма подтверждения удаления отправлена)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index') # На главную после удаления
        
    context = {'form': form}
    # Используем шаблон create.html (вероятно, там есть логика отображения кнопки удаления)
    return render(request, 'blog/create.html', context)


@login_required
def add_comment(request, post_id):
    """
    Добавление комментария к посту.
    
    Доступно только авторизованным пользователям.
    Автор комментария устанавливается автоматически.
    """
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST or None)
    
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        
    # Всегда редирект на страницу поста (даже если ошибка валидации формы)
    return redirect('blog:post_detail', post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """
    Редактирование комментария.
    
    Доступно только автору комментария.
    """
    comment = get_object_or_404(Comment, id=comment_id)
    
    # Редактировать можно только свой комментарий
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id)
        
    form = CommentForm(request.POST or None, instance=comment)
    
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
        
    context = {'comment': comment, 'form': form}
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    """
    Удаление комментария.
    
    Доступно только автору комментария.
    Требует подтверждения через POST-запрос.
    """
    comment = get_object_or_404(Comment, id=comment_id)
    
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id)
        
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id)
        
    context = {'comment': comment}
    return render(request, 'blog/comment.html', context)


def profile(request, username):
    """
    Страница профиля пользователя.
    
    Отображает информацию о пользователе и список его постов.
    Для чужих профилей показываются только опубликованные посты.
    """
    # Получаем пользователя по имени
    profile_user = get_object_or_404(User, username=username)
    
    # Логика отображения постов:
    if request.user != profile_user:
        # Если смотрим чужой профиль — только опубликованные посты
        post_list = date_filter(
            comment_calc(
                is_public(profile_user.post.all())
            ).order_by('title')
        )
    else:
        # Если свой профиль — видим все посты (даже черновики)
        post_list = comment_calc(
            profile_user.post.all()
        ).order_by('title').order_by('-pub_date')
        
    post_list_pag = get_paginator(request, post_list)
    
    context = {
        'profile': profile_user,
        'page_obj': post_list_pag,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """
    Страница редактирования профиля.
    
    Доступна только авторизованным пользователям для редактирования своих данных.
    """
    # Получаем текущего пользователя
    instance = get_object_or_404(User, username__exact=request.user.username)
    
    # Форма редактирования пользователя
    form = UserEditForm(request.POST or None, instance=instance)
    context = {'form': form}
    
    if form.is_valid():
        form.save()
        username = form.cleaned_data['username']
        return redirect('blog:profile', username=username)
        
    return render(request, 'blog/user.html', context)