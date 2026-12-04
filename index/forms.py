from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Comment, Blog


class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ('title', 'description', 'image', 'content')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'content': forms.Textarea(attrs={'rows': 10}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        labels = {'text': 'Комментарий'}
        widgets = {'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Поделитесь своим мнением о статье'})}


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Имя пользователя', widget=forms.TextInput(attrs={'autofocus': True, 'autocomplete': 'username'}))
    password = forms.CharField(label='Пароль', strip=False, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))
    error_messages = {
        'invalid_login': 'Неверное имя пользователя или пароль.',
        'inactive': 'Эта учётная запись неактивна.',
    }


class FeedbackForm(forms.Form):
    DESIGN_CHOICES = [('excellent', 'Отлично'), ('good', 'Хорошо'), ('poor', 'Нужно улучшить')]
    TOPIC_CHOICES = [('ml', 'Машинное обучение'), ('vision', 'Компьютерное зрение'),
                     ('nlp', 'Обработка естественного языка')]
    name = forms.CharField(label='Имя', min_length=2, max_length=100)
    email = forms.EmailField(label='Электронная почта (необязательно)', required=False)
    rating = forms.IntegerField(label='Оценка полезности материалов от 1 до 5', min_value=1, max_value=5)
    design = forms.ChoiceField(label='Как вы оцениваете оформление сайта?',
                               choices=DESIGN_CHOICES, widget=forms.RadioSelect)
    topic = forms.ChoiceField(label='О каком направлении ИИ вы хотите узнать больше?', choices=TOPIC_CHOICES)
    liked = forms.MultipleChoiceField(
        label='Что вам понравилось? (необязательно)', required=False,
        choices=[('content', 'Содержание'), ('navigation', 'Навигация'), ('resources', 'Полезные ссылки')],
        widget=forms.CheckboxSelectMultiple)
    message = forms.CharField(label='Ваши пожелания', min_length=10, max_length=2000,
                              widget=forms.Textarea(attrs={'rows': 5}))
