"""
Модели данных для приложения блога.

Определяет структуру базы данных для публикаций, категорий, местоположений и комментариев.
"""
from django.db import models
# Получаем модель пользователя для связи ForeignKey
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime

User = get_user_model()


class BaseModel(models.Model):
    """
    Абстрактный базовый класс для общих полей моделей.
    
    Содержит поля is_published и created_at, которые наследуются другими моделями.
    Не создает отдельной таблицы в базе данных (abstract = True).
    """
    # Флаг публикации: позволяет скрывать контент без удаления из БД
    is_published = models.BooleanField(
        default=True,
        verbose_name='Опубликовано',
        help_text='Снимите галочку, чтобы скрыть публикацию.'
    )
    # Дата и время создания записи (автоматически при сохранении)
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Добавлено'
    )

    class Meta:
        abstract = True  # Указывает Django не создавать таблицу для этой модели


class Post(BaseModel):
    """
    Модель публикации (поста) в блоге.
    
    Наследует поля is_published и created_at от BaseModel.
    Связана с автором (User), категорией (Category) и местоположением (Location).
    """
    title = models.CharField(max_length=256, verbose_name='Заголовок')
    text = models.TextField(verbose_name='Текст')
    # Дата публикации: может быть установлена в будущем для отложенного постинга
    pub_date = models.DateTimeField(
        verbose_name='Дата и время публикации',
        help_text=('Если установить дату и время в будущем'
                   ' — можно делать отложенные публикации. Оставить пустым чтобы опубликовать сейчас'),
        blank=True,  # Поле необязательно для заполнения в форме
        null=True    # В БД может храниться как NULL
    )
    # Связь "многие к одному": у одного автора много постов
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,  # При удалении автора удаляются все его посты
        related_name='post',       # Обратная связь: user.post.all()
        verbose_name='Автор публикации'
    )
    # Местоположение: при удалении места поле обнуляется (SET_NULL)
    location = models.ForeignKey(
        'Location',
        on_delete=models.SET_NULL,
        null=True,
        related_name='post',
        blank=True,
        verbose_name='Местоположение'
    )
    # Категория: при удалении категории поле обнуляется
    category = models.ForeignKey(
        'Category',
        on_delete=models.SET_NULL,
        null=True,
        related_name='post',
        verbose_name='Категория'
    )
    # Изображение поста: загружается в папку media/blogicum_images
    image = models.ImageField('Фото', upload_to='blogicum_images', blank=True)

    def save(self, *args, **kwargs):
        """
        Переопределенный метод сохранения.
        
        Автоматически устанавливает pub_date на текущее время,
        если пост создается впервые (not self.pk) и дата не указана.
        """
        if not self.pk and not self.pub_date:
            self.pub_date = datetime.now().strftime('%Y-%m-%dT%H:%M')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'


class Category(BaseModel):
    """
    Модель категории для группировки публикаций.
    
    Имеет уникальное текстовое поле slug для использования в URL.
    """
    title = models.CharField(max_length=256, verbose_name='Заголовок')
    description = models.TextField(verbose_name='Описание')
    # Slug: строка только из латиницы, цифр, дефисов и подчеркиваний
    slug = models.SlugField(
        unique=True,  # Значения должны быть уникальны во всей таблице
        verbose_name='Идентификатор',
        help_text=('Идентификатор страницы для URL; разрешены'
                   ' символы латиницы, цифры, дефис и подчёркивание.')
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'


class Location(BaseModel):
    """
    Модель географического местоположения.
    
    Используется для привязки постов к месту проведения события.
    """
    name = models.CharField(max_length=256, verbose_name='Название места')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'


class Comment(models.Model):
    """
    Модель комментария к публикации.
    
    Связана с постом (ForeignKey) и автором (User).
    Имеет автоматическую дату создания.
    """
    text = models.TextField('Текст комментария')
    # Связь с постом: при удалении поста удаляются комментарии (CASCADE)
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        verbose_name='Комментарий',
        related_name='comments',  # Обратная связь: post.comments.all()
    )
    created_at = models.DateTimeField(auto_now_add=True)
    # Автор комментария: при удалении пользователя комментарии удаляются
    author = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        verbose_name = 'комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ('created_at',)  # Сортировка по возрастанию даты (старые внизу)

    def __str__(self) -> str:
        return self.text