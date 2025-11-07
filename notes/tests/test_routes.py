from http import HTTPStatus

import pytest
from django.urls import reverse
from pytest_django.asserts import assertRedirects


@pytest.mark.django_db
@pytest.mark.parametrize(
    'name',
    ('news:home', 'users:login', 'users:logout', 'users:signup'),
)
def test_pages_availability_for_anonymous_user(client, name):
    """Главная страница и страницы авторизации доступны анонимному пользователю."""
    url = reverse(name)
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_news_detail_page_availability_for_anonymous_user(client, news):
    """Страница отдельной новости доступна анонимному пользователю."""
    url = reverse('news:detail', args=(news.id,))
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
@pytest.mark.parametrize(
    'name',
    ('news:edit', 'news:delete'),
)
def test_pages_availability_for_author(author_client, name, comment):
    """Страницы редактирования и удаления комментария доступны автору."""
    url = reverse(name, args=(comment.id,))
    response = author_client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
@pytest.mark.parametrize(
    'parametrized_client, expected_status',
    (
        (pytest.lazy_fixture('author_client'), HTTPStatus.OK),
        (pytest.lazy_fixture('reader_client'), HTTPStatus.NOT_FOUND),
    ),
)
@pytest.mark.parametrize(
    'name',
    ('news:edit', 'news:delete'),
)
def test_pages_availability_for_different_users(
    parametrized_client, name, comment, expected_status
):
    """Авторизованный пользователь не может зайти на страницы редактирования 
    или удаления чужих комментариев."""
    url = reverse(name, args=(comment.id,))
    response = parametrized_client.get(url)
    assert response.status_code == expected_status


@pytest.mark.django_db
@pytest.mark.parametrize(
    'name',
    ('news:edit', 'news:delete'),
)
def test_redirects_for_anonymous_user(client, name, comment):
    """Анонимный пользователь перенаправляется на страницу авторизации."""
    login_url = reverse('users:login')
    url = reverse(name, args=(comment.id,))
    expected_url = f'{login_url}?next={url}'
    response = client.get(url)
    assertRedirects(response, expected_url)



# from http import HTTPStatus

# from django.contrib.auth import get_user_model
# from django.test import TestCase
# from django.urls import reverse

# from notes.models import Note

# User = get_user_model()


# class TestRoutes(TestCase):
#     """Тесты маршрутов."""

#     @classmethod
#     def setUpTestData(cls):
#         # Создаём двух пользователей с разными именами.
#         cls.author = User.objects.create(username='Автор')
#         cls.reader = User.objects.create(username='Читатель')
#         # Создаём заметку от имени автора.
#         cls.note = Note.objects.create(
#             title='Заголовок',
#             text='Текст',
#             slug='note-slug',
#             author=cls.author,
#         )

#     def test_pages_availability_for_anonymous_user(self):
#         """Главная страница доступна анонимному пользователю."""
#         url = reverse('notes:home')
#         response = self.client.get(url)
#         self.assertEqual(response.status_code, HTTPStatus.OK)

#     def test_pages_availability_for_auth_user(self):
#         """Страницы списка заметок, добавления и успеха доступны авторизованному пользователю."""
#         # Логиним пользователя.
#         self.client.force_login(self.reader)
#         urls = (
#             'notes:list',
#             'notes:add',
#             'notes:success',
#         )
#         for name in urls:
#             with self.subTest(name=name):
#                 url = reverse(name)
#                 response = self.client.get(url)
#                 self.assertEqual(response.status_code, HTTPStatus.OK)

#     def test_availability_for_note_detail_edit_and_delete(self):
#         """Страницы отдельной заметки, редактирования и удаления доступны только автору."""
#         users_statuses = (
#             (self.author, HTTPStatus.OK),
#             (self.reader, HTTPStatus.NOT_FOUND),
#         )
#         for user, status in users_statuses:
#             # Логиним пользователя в клиенте.
#             self.client.force_login(user)
#             # Для каждой пары "пользователь - ожидаемый ответ"
#             # перебираем имена тестируемых страниц.
#             for name in ('notes:detail', 'notes:edit', 'notes:delete'):
#                 with self.subTest(user=user, name=name):
#                     url = reverse(name, args=(self.note.slug,))
#                     response = self.client.get(url)
#                     self.assertEqual(response.status_code, status)

#     def test_redirect_for_anonymous_client(self):
#         """Анонимный пользователь перенаправляется на страницу логина."""
#         # Сохраняем адрес страницы логина.
#         login_url = reverse('users:login')
#         # В цикле перебираем имена страниц, с которых ожидаем редирект.
#         urls = (
#         ('notes:detail', (self.note.slug,)),
#         ('notes:edit', (self.note.slug,)),
#         ('notes:delete', (self.note.slug,)),
#         )
#         for name, args in urls:
#             with self.subTest(name=name):
#                 url = reverse(name, args=args)
#                 redirect_url = f'{login_url}?next={url}'
#                 response = self.client.get(url)
#                 self.assertRedirects(response, redirect_url)

#     def test_user_auth_pages_availability(self):
#         """Страницы регистрации, входа и выхода доступны всем пользователям."""
#         urls = (
#             'users:login',
#             'users:logout',
#             'users:signup',
#         )
#         for name in urls:
#             with self.subTest(name=name):
#                 url = reverse(name)
#                 response = self.client.get(url)
#                 self.assertEqual(response.status_code, HTTPStatus.OK)