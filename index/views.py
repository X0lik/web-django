from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from .forms import FeedbackForm, CommentForm, BlogForm
from .models import Blog


def newpost(request):
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    if not request.user.is_superuser:
        raise PermissionDenied
    form = BlogForm(request.POST if request.method == 'POST' else None,
                    request.FILES if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog')
    return render(request, 'newpost.html', {'form': form})


def videopost(request):
    return render(request, 'videopost.html', {'MEDIA_URL': settings.MEDIA_URL})


def blog(request):
    return render(request, 'blog.html', {'posts': Blog.objects.all()})


def blogpost(request, parametr):
    post = get_object_or_404(Blog, pk=parametr)
    if request.method == 'POST' and not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    form = CommentForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect(post)
    comments = post.comments.select_related('author').all()
    return render(request, 'blogpost.html', {'post_1': post, 'form': form, 'comments': comments})


def registration(request):
    if request.user.is_authenticated:
        return redirect('index')
    regform = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and regform.is_valid():
        user = regform.save(commit=False)
        user.is_staff = False
        user.is_superuser = False
        user.is_active = True
        user.save()
        return redirect('login')
    return render(request, 'registration.html', {'regform': regform})
  
def index(request):
    return render(request, 'about.html')

def links(request):
    return render(request, 'links.html')


def feedback(request):
    data = None
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            cleaned = form.cleaned_data
            data = dict(
                name=cleaned['name'],
                email=cleaned['email'],
                rating=cleaned['rating'],
                design=dict(form.fields['design'].choices)[cleaned['design']],
                topic=dict(form.fields['topic'].choices)[cleaned['topic']],
                liked=[dict(form.fields['liked'].choices)[value] for value in cleaned['liked']],
                message=cleaned['message'],
            )
            form = None
    else:
        form = FeedbackForm()
    return render(request, 'pool.html', {'form': form, 'data': data})
