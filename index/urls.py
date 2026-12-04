# index/urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from .forms import LoginForm
from index import views

urlpatterns = [
    path('newpost/', views.newpost, name='newpost'),
    path('video/', views.videopost, name='videopost'),
    path('blog/', views.blog, name='blog'),
    path('blogpost/<int:parametr>/', views.blogpost, name='blogpost'),
    path('registration/', views.registration, name='registration'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html', authentication_form=LoginForm), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.index, name='index'),
    path('links', views.links, name='links'),
    path('feedback/', views.feedback, name='feedback'),
    path('pool/', views.feedback, name='pool'),
]
