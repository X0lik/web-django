from django.test import TestCase

from django.urls import reverse

from .forms import FeedbackForm


class FeedbackTests(TestCase):
    def setUp(self):
        self.values = dict(name='Анна', email='', rating=5, design='good',
                           topic='ml', liked=['content', 'resources'],
                           message='Хочу больше примеров кода.')

    def test_empty_form(self):
        response = self.client.get(reverse('pool'))
        self.assertContains(response, 'type="radio"')
        self.assertContains(response, 'type="checkbox"')
        self.assertContains(response, '<select')
        self.assertContains(response, '<textarea')
        self.assertIsNone(response.context['data'])

    def test_accepted_data_replaces_form(self):
        response = self.client.post(reverse('pool'), self.values)
        self.assertIsNone(response.context['form'])
        self.assertContains(response, 'Спасибо за отзыв, Анна!')
        self.assertContains(response, 'Полезные ссылки')
        self.assertContains(response, 'Не указана')
        self.assertNotContains(response, '<form')

    def test_invalid_data_remains_editable(self):
        for field, value in [('name', 'А'), ('name', 'А' * 101),
                             ('rating', 0), ('rating', 6), ('email', 'bad'),
                             ('design', 'unknown'), ('topic', 'unknown'),
                             ('liked', ['unknown']), ('message', 'Коротко'),
                             ('message', 'А' * 2001)]:
            with self.subTest(field=field, value=str(value)[:20]):
                response = self.client.post(reverse('pool'), {**self.values, field: value})
                self.assertIn(field, response.context['form'].errors)
                self.assertEqual(response.context['form'].data['name'],
                                 value if field == 'name' else self.values['name'])
                self.assertIsNone(response.context['data'])

    def test_optional_checkboxes_and_escaped_output(self):
        values = {**self.values, 'liked': [], 'message': '<script>alert(1)</script>'}
        self.assertTrue(FeedbackForm(values).is_valid())
        response = self.client.post(reverse('pool'), values)
        self.assertContains(response, '&lt;script&gt;alert(1)&lt;/script&gt;')


class AccountTests(TestCase):
    def test_registration_login_logout(self):
        from django.contrib.auth import get_user_model
        password = 'Study-Example-73!Strong'
        response = self.client.post(reverse('registration'), {
            'username': 'student', 'password1': password, 'password2': password,
            'is_staff': 'True', 'is_superuser': 'True',
        })
        self.assertRedirects(response, reverse('login'))
        user = get_user_model().objects.get(username='student')
        self.assertTrue(user.check_password(password))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertIsNone(user.last_login)
        self.assertContains(self.client.get(reverse('login')), 'Имя пользователя')
        response = self.client.post(reverse('login'), {'username':'student', 'password':password})
        self.assertRedirects(response, reverse('index'))
        response = self.client.get(reverse('index'))
        self.assertContains(response, 'Здравствуйте, student!')
        self.assertNotContains(response, '>Регистрация</a>')
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertRedirects(self.client.post(reverse('logout')), reverse('index'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invalid_registration_and_login(self):
        response = self.client.post(reverse('registration'), {
            'username': 'student', 'password1': '123', 'password2': '456',
        })
        self.assertTrue(response.context['regform'].errors)
        self.assertEqual(response.context['regform'].data['username'], 'student')
        response = self.client.post(reverse('login'), {'username':'missing','password':'wrong'})
        self.assertContains(response, 'Неверное имя пользователя или пароль.')

    def test_external_login_redirect_is_rejected(self):
        from django.contrib.auth import get_user_model
        get_user_model().objects.create_user('student', password='Study-Example-73!Strong')
        response = self.client.post(reverse('login'), {
            'username': 'student', 'password': 'Study-Example-73!Strong',
            'next': 'https://example.com/',
        })
        self.assertRedirects(response, reverse('index'))

    def test_admin_can_view_users(self):
        from django.contrib.auth import get_user_model
        admin = get_user_model().objects.create_superuser('administrator', password='Study-Admin-73!Strong')
        self.assertTrue(self.client.login(username=admin.username, password='Study-Admin-73!Strong'))
        self.assertEqual(self.client.get('/admin/auth/user/').status_code, 200)
        self.assertEqual(self.client.get(f'/admin/auth/user/{admin.pk}/change/').status_code, 200)
        self.client.post('/admin/logout/')
        self.assertNotIn('_auth_user_id', self.client.session)


class BlogTests(TestCase):
    def test_admin_creation_editing_and_permissions(self):
        from django.contrib.auth import get_user_model
        from .models import Blog
        admin = get_user_model().objects.create_superuser('blog_admin', password='Test-Blog-73!Strong')
        self.client.force_login(admin)
        values = {'title': 'Тестовая статья', 'description': 'Краткое описание',
                  'content': 'Полный текст статьи', 'posted_0': '2026-12-03',
                  'posted_1': '12:00:00', '_save': 'Сохранить'}
        self.assertRedirects(self.client.post(reverse('admin:index_blog_add'), values),
                             reverse('admin:index_blog_changelist'))
        article = Blog.objects.get()
        self.assertEqual(str(article), values['title'])
        self.assertContains(self.client.get(reverse('admin:index_blog_changelist')), article.title)
        values['title'] = 'Изменённый заголовок'
        self.assertRedirects(self.client.post(reverse('admin:index_blog_change', args=[article.pk]), values),
                             reverse('admin:index_blog_changelist'))
        article.refresh_from_db()
        self.assertEqual(article.title, values['title'])
        values['content'] = ''
        response = self.client.post(reverse('admin:index_blog_change', args=[article.pk]), values)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['adminform'].form.errors)
        self.client.logout()
        self.assertEqual(self.client.get(reverse('admin:index_blog_add')).status_code, 302)
        user = get_user_model().objects.create_user('reader', password='Test-Reader-73!Strong')
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('admin:index_blog_add')).status_code, 302)

    def test_publication_date_is_calculated_for_each_article(self):
        from .models import Blog
        from django.utils import timezone
        before = timezone.now()
        article = Blog.objects.create(title='Новая статья', description='Описание', content='Текст')
        self.assertGreaterEqual(article.posted, before)
        self.assertLessEqual(article.posted, timezone.now())


class BlogPageTests(TestCase):
    def test_feed_details_and_missing_article(self):
        from .models import Blog
        from django.utils import timezone
        from datetime import timedelta
        older = Blog.objects.create(title='Первая статья', description='Краткий текст первой',
                                    content='Первый абзац.\n\nВторой абзац.',
                                    posted=timezone.now() - timedelta(days=1))
        newer = Blog.objects.create(title='Новая статья', description='Краткий текст новой',
                                    content='<script>alert(1)</script>')
        response = self.client.get(reverse('blog'))
        self.assertEqual(list(response.context['posts']), [newer, older])
        for post in [older, newer]:
            self.assertContains(response, post.title)
            self.assertContains(response, post.description)
            self.assertContains(response, post.get_absolute_url())
            detail = self.client.get(post.get_absolute_url())
            self.assertContains(detail, post.title)
            self.assertContains(detail, '>Назад</a>')
        self.assertNotContains(response, 'Первый абзац.')
        self.assertContains(self.client.get(older.get_absolute_url()), '<p>Первый абзац.</p>')
        self.assertContains(self.client.get(newer.get_absolute_url()), '&lt;script&gt;')
        self.assertEqual(self.client.get(reverse('blogpost', args=[99999])).status_code, 404)

    def test_empty_feed(self):
        self.assertContains(self.client.get(reverse('blog')), 'Статей пока нет.')


class CommentTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        from .models import Blog
        self.user = get_user_model().objects.create_user('commenter', password='Test-Comment-73!Strong')
        self.post = Blog.objects.create(title='Статья', description='Описание', content='Текст')
        self.other = Blog.objects.create(title='Другая статья', description='Описание', content='Текст')
        self.url = self.post.get_absolute_url()

    def test_guest_cannot_post(self):
        from .models import Comment
        response = self.client.get(self.url)
        self.assertContains(response, 'войдите на сайт')
        self.assertNotContains(response, 'Отправить комментарий')
        response = self.client.post(self.url, {'text': 'Попытка отправки'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('login') + '?next='))
        self.assertFalse(Comment.objects.exists())

    def test_author_and_post_are_assigned_by_server(self):
        from .models import Comment
        self.assertTrue(self.client.login(username='commenter', password='Test-Comment-73!Strong'))
        response = self.client.post(self.url, {'text':'Моё мнение', 'author':999,
                                             'post':self.other.pk, 'date':'2000-01-01'})
        self.assertRedirects(response, self.url)
        comment = Comment.objects.get()
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.post, self.post)
        self.assertNotEqual(comment.date.year, 2000)
        self.client.get(self.url)
        self.assertEqual(Comment.objects.count(), 1)

    def test_validation(self):
        from .models import Comment
        self.client.force_login(self.user)
        for text in ['', '   ', 'x' * 3001]:
            response = self.client.post(self.url, {'text':text})
            self.assertIn('text', response.context['form'].errors)
        self.assertFalse(Comment.objects.exists())

    def test_only_article_comments_newest_first_and_escaped(self):
        from .models import Comment
        from django.utils import timezone
        from datetime import timedelta
        older = Comment.objects.create(post=self.post, author=self.user, text='Старый', date=timezone.now()-timedelta(days=1))
        newer = Comment.objects.create(post=self.post, author=self.user, text='<script>alert(1)</script>\nНовая строка')
        Comment.objects.create(post=self.other, author=self.user, text='Другой пост')
        response = self.client.get(self.url)
        self.assertEqual(list(response.context['comments']), [newer, older])
        self.assertNotContains(response, 'Другой пост')
        self.assertContains(response, '&lt;script&gt;alert(1)&lt;/script&gt;')
        self.assertContains(response, 'commenter')

    def test_csrf_required(self):
        from django.test import Client
        from .models import Comment
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(self.url, {'text':'Без токена'}).status_code, 403)
        self.assertFalse(Comment.objects.exists())


class MediaTests(TestCase):
    def test_newpost_permissions_upload_and_invalid_image(self):
        import tempfile
        from io import BytesIO
        from PIL import Image
        from django.contrib.auth import get_user_model
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from .models import Blog
        url = reverse('newpost')
        self.assertEqual(self.client.get(url).status_code, 302)
        user = get_user_model().objects.create_user('writer', password='Test-Writer-73!Strong', is_staff=True)
        self.client.force_login(user)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, {'title':'Forbidden'}).status_code, 403)
        user.is_superuser = True
        user.save()
        self.client.force_login(user)
        self.assertContains(self.client.get(url), 'multipart/form-data')
        data = dict(title='Статья с картинкой', description='Описание', content='Полный текст')
        with tempfile.TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            bad = SimpleUploadedFile('fake.jpg', b'not an image', content_type='image/jpeg')
            response = self.client.post(url, {**data, 'image':bad})
            self.assertIn('image', response.context['form'].errors)
            self.assertFalse(Blog.objects.exists())
            buffer = BytesIO()
            Image.new('RGB', (16,16), 'blue').save(buffer, format='PNG')
            image = SimpleUploadedFile('test.png', buffer.getvalue(), content_type='image/png')
            self.assertRedirects(self.client.post(url, {**data,'image':image}), reverse('blog'))
            post = Blog.objects.get()
            self.assertTrue(post.image.storage.exists(post.image.name))
            self.assertContains(self.client.get(post.get_absolute_url()), post.image.url)

    def test_video_page(self):
        response = self.client.get(reverse('videopost'))
        self.assertContains(response, '<video', count=2)
        self.assertContains(response, 'type="video/mp4"', count=2)
        self.assertContains(response, '/media/videos/learning.mp4')
        self.assertContains(response, '/media/videos/network-poster.jpg')


class BlogAuthorTests(TestCase):
    def test_nullable_author_and_set_null_on_delete(self):
        from django.contrib.auth import get_user_model
        from .models import Blog
        post = Blog.objects.create(title='Без автора', description='Описание', content='Текст')
        self.assertIsNone(post.author)
        user = get_user_model().objects.create_user('author')
        post.author = user
        post.save()
        user.delete()
        post.refresh_from_db()
        self.assertIsNone(post.author)

    def test_admin_can_choose_author_and_newpost_sets_current_user(self):
        from django.contrib.auth import get_user_model
        from .models import Blog
        User = get_user_model()
        admin = User.objects.create_superuser('author_admin', password='Author-Admin-73!Strong')
        author = User.objects.create_user('article_author')
        self.client.force_login(admin)
        data = dict(title='Авторская статья', description='Описание', content='Текст',
                    posted_0='2026-12-04', posted_1='12:00:00', author=author.pk, _save='Сохранить')
        self.assertRedirects(self.client.post(reverse('admin:index_blog_add'), data), reverse('admin:index_blog_changelist'))
        self.assertEqual(Blog.objects.get().author, author)
        self.assertRedirects(self.client.post(reverse('newpost'), {
            'title':'Статья с сайта', 'description':'Описание', 'content':'Текст', 'author':author.pk,
        }), reverse('blog'))
        self.assertEqual(Blog.objects.get(title='Статья с сайта').author, admin)
