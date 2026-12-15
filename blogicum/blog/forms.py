"""Формы публикации, комментария и профиля."""

from django import forms

from .models import Comment, Post, User


class PostForm(forms.ModelForm):
    """Автор и статус модерации определяются на сервере."""

    class Meta:
        model = Post
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image')
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
        }


class CommentForm(forms.ModelForm):
    """Пользователь задаёт только текст комментария."""

    class Meta:
        model = Comment
        fields = ('text',)


class ProfileForm(forms.ModelForm):
    """Доступные владельцу поля профиля."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
