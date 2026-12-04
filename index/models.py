from django.db import models
from django.utils import timezone
from django.urls import reverse
from django.conf import settings


class Blog(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    description = models.TextField('Краткое содержание', max_length=1000)
    content = models.TextField('Полное содержание')
    image = models.ImageField('Изображение', upload_to='blog/%Y/%m/', blank=True)
    posted = models.DateTimeField('Опубликована', default=timezone.now, db_index=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                               on_delete=models.SET_NULL, related_name='blog_posts',
                               verbose_name='Автор')

    class Meta:
        verbose_name = 'Статья блога'
        verbose_name_plural = 'Статьи блога'
        ordering = ['-posted', '-pk']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blogpost', kwargs={'parametr': self.pk})


class Comment(models.Model):
    text = models.TextField('Комментарий', max_length=3000)
    date = models.DateTimeField('Дата добавления', default=timezone.now, db_index=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name='blog_comments', verbose_name='Автор')
    post = models.ForeignKey(Blog, on_delete=models.CASCADE,
                             related_name='comments', verbose_name='Статья')

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['-date', '-pk']

    def __str__(self):
        return f'{self.author}: {self.text[:60]}'
