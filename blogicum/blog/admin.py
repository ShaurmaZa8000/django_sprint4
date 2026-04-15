"""
Настройка административной панели для приложения блога.

Регистрирует модели в админке и настраивает отображение для Post.
"""
from django.contrib import admin

from .models import Category, Location, Post, Comment

# Простая регистрация моделей (используются настройки по умолчанию)
admin.site.register(Category)
admin.site.register(Location)
# admin.site.register(Post)  # Закомментировано, так как Post регистрируется ниже с кастомными настройками


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """
    Настройка отображения модели Post в административной панели.
    
    Определяет список отображаемых полей, фильтры, поиск и группировку полей формы.
    """
    # Поля, отображаемые в списке всех публикаций
    list_display = (
        'title',       # Заголовок поста
        'author',      # Автор публикации
        'category',    # Категория
        'location',    # Местоположение
        'pub_date',    # Дата публикации
        'is_published',# Статус публикации
        'created_at',  # Дата создания
    )
    # Поля, которые можно редактировать прямо из списка (без перехода в форму)
    list_editable = ('is_published',)
    # Фильтры в правой панели для быстрого отбора записей
    list_filter = ('category', 'is_published', 'pub_date')
    # Поля, по которым работает поиск в верхней панели
    search_fields = ('title', 'text', 'author__username')
    # Навигация по датам (дропдаун сверху для фильтрации по периодам)
    date_hierarchy = 'pub_date'
    
    # Группировка полей в форме редактирования/создания
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'text', 'author', 'category', 'location', 'image')
        }),
        ('Даты', {
            'fields': ('pub_date', 'created_at'),
        }),
        ('Публикация', {
            'fields': ('is_published',),
        }),
    )
    
    # Поля, доступные только для чтения (нельзя изменить вручную)
    readonly_fields = ('created_at',)


admin.site.register(Comment)