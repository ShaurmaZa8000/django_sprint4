"""
Формы для приложения блога.

Определяет формы для создания/редактирования постов, комментариев и профиля пользователя.
"""
from django import forms
# Получаем модель пользователя для формы редактирования профиля
from django.contrib.auth import get_user_model

from django.utils import timezone  
from django.core.exceptions import ValidationError
from datetime import datetime

from blog.models import Post, Comment
User = get_user_model()


class UserEditForm(forms.ModelForm):
    """
    Форма для редактирования данных профиля пользователя.
    
    Позволяет изменять имя пользователя, email, имя и фамилию.
    """
    class Meta:
        model = User
        # Поля, доступные для редактирования
        fields = ('username', 'email', 'first_name', 'last_name')


class CreatePostForm(forms.ModelForm):
    """
    Форма для создания и редактирования публикаций.
    
    Включает все основные поля поста, включая загрузку изображения.
    Виджет pub_date настроен на отображение в формате datetime-local для HTML5 input.
    """
    class Meta:
        model = Post
        # Все поля, которые пользователь может заполнить
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image', 'is_published')
        widgets = {
            # Виджет для выбора даты и времени с предустановленным текущим значением
            'pub_date': forms.DateTimeInput(attrs={'type': 'datetime-local',
                                                   'value': datetime.now().strftime('%Y-%m-%dT%H:%M')})
        }
        help_texts = {
            # Подсказка для поля даты публикации
            'pub_date': 'Оставьте пустым для публикации сейчас. Можно установить будущую дату для отложенной публикации.',
        }
    # Метод валидации даты публикации (закомментирован, но готов к использованию)
    # def clean_pub_date(self):
    #     pub_date = self.cleaned_data.get('pub_date')
    #     if pub_date and pub_date < timezone.now():
    #         raise ValidationError('Нельзя установить дату в прошлом!')
    #     return pub_date
    

class CommentForm(forms.ModelForm):
    """
    Форма для добавления комментария к посту.
    
    Содержит только поле текста, остальные данные (автор, пост) заполняются автоматически.
    """
    class Meta:
        model = Comment
        fields = ('text',)  # Только текст комментария