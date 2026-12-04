from django.contrib import admin

from .models import Blog, Comment


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'posted']
    list_filter = ['posted', 'author']
    search_fields = ['title', 'description', 'content', 'author__username']
    list_select_related = ['author']
    date_hierarchy = 'posted'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'date']
    list_filter = ['date']
    search_fields = ['text', 'author__username', 'post__title']
    list_select_related = ['author', 'post']
