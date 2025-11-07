from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from notes.forms import NoteForm
from notes.models import Note

User = get_user_model()


class TestListPage(TestCase):
    """Тесты страницы со списком заметок."""

    @classmethod
    def setUpTestData(cls):
        # Создаём двух пользователей.
        cls.author = User.objects.create(username='Автор')
        cls.reader = User.objects.create(username='Читатель')
        # Создаём заметку от имени автора.
        cls.note = Note.objects.create(
            title='Заголовок',
            text='Текст',
            slug='note-slug',
            author=cls.author,
        )
        # URL страницы списка заметок.
        cls.url = reverse('notes:list')

    def test_note_in_list_for_author(self):
        """Заметка передаётся на страницу со списком заметок автора."""
        # Авторизуемся под автором заметки.
        self.client.force_login(self.author)
        response = self.client.get(self.url)
        # Получаем список объектов из словаря контекста.
        object_list = response.context['object_list']
        # Проверяем, что заметка находится в списке.
        self.assertIn(self.note, object_list)

    def test_note_not_in_list_for_another_user(self):
        """Заметка не попадает в список заметок другого пользователя."""
        # Авторизуемся под читателем.
        self.client.force_login(self.reader)
        response = self.client.get(self.url)
        # Получаем список объектов из словаря контекста.
        object_list = response.context['object_list']
        # Проверяем, что заметки нет в списке.
        self.assertNotIn(self.note, object_list)


class TestNotePages(TestCase):
    """Тесты страниц создания и редактирования заметки."""

    @classmethod
    def setUpTestData(cls):
        # Создаём пользователя.
        cls.author = User.objects.create(username='Автор')
        # Создаём заметку.
        cls.note = Note.objects.create(
            title='Заголовок',
            text='Текст',
            slug='note-slug',
            author=cls.author,
        )
        # URL страницы создания заметки.
        cls.add_url = reverse('notes:add')
        # URL страницы редактирования заметки.
        cls.edit_url = reverse('notes:edit', args=(cls.note.slug,))

    def test_authorized_client_has_form_on_add_page(self):
        """На страницу создания заметки передаётся форма."""
        # Авторизуемся под автором.
        self.client.force_login(self.author)
        response = self.client.get(self.add_url)
        # Проверяем, что форма есть в контексте.
        self.assertIn('form', response.context)
        # Проверяем, что объект формы соответствует нужному классу.
        self.assertIsInstance(response.context['form'], NoteForm)

    def test_authorized_client_has_form_on_edit_page(self):
        """На страницу редактирования заметки передаётся форма."""
        # Авторизуемся под автором.
        self.client.force_login(self.author)
        response = self.client.get(self.edit_url)
        # Проверяем, что форма есть в контексте.
        self.assertIn('form', response.context)
        # Проверяем, что объект формы соответствует нужному классу.
        self.assertIsInstance(response.context['form'], NoteForm)