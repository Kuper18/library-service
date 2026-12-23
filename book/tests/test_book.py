from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from book.models import Author, Book
from book.serializers.book import BookListSerializer, BookSerializer


def make_author(**kwargs):
    data = {
        "first_name": "Steven",
        "last_name": "King",
    }
    data.update(kwargs)

    return Author.objects.create(**data)


def make_user(**kwargs):
    data = {
        "email": "test.user@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "password": "Password@!!123",
    }
    data.update(kwargs)
    return get_user_model().objects.create_user(**data)


def make_book(**kwargs):
    data = {
        "title": "Test Book",
        "inventory": 10,
        "daily_fee": 12.3,
        "cover": "SOFT",
    }
    data.update(kwargs)

    return Book.objects.create(**data)


class TestBookList(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = make_user()
        self.client.force_authenticate(user=self.user)
        self.url = reverse("book-list")
        for title in ["Test Book", "Test Book 2"]:
            make_book(title=title)

    def test_list_book_can_get_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.get(self.url)

        books = Book.objects.all()
        serializer = BookListSerializer(books, many=True)

        self.assertEqual(serializer.data, res.data["results"])
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_list_book_can_get_authorized_user(self):
        res = self.client.get(self.url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_is_paginated_response(self):
        res = self.client.get(self.url)

        for key in ("next", "count", "previous", "results"):
            self.assertIn(key, res.data)


class TestBookCreateOrUpdate(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = make_user(is_staff=True)
        self.client.force_authenticate(user=self.user)
        self.url = reverse("book-list")
        self.update_url = lambda pk: reverse("book-detail", kwargs={"pk": pk})

        self.payload = {
            "title": "Test Book",
            "inventory": 10,
            "daily_fee": 12.3,
            "cover": "SOFT",
            "authors": [make_author().pk],
        }

    def test_create_book_cannot_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.post(self.url, self.payload)

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_book_can_only_admin(self):
        self.user.is_staff = False
        self.user.save()
        res = self.client.post(self.url, self.payload)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_book(self):
        res = self.client.post(self.url, self.payload)

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Book.objects.filter(pk=res.data["id"]).exists())

    def test_required_payload(self):
        res = self.client.post(self.url, dict({}))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        for key in ("authors", "title", "daily_fee", "cover", "inventory"):
            self.assertIn(key, res.data)

    def test_non_negative_inventory_value(self):
        self.payload["inventory"] = -1
        res = self.client.post(self.url, self.payload)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_book(self):
        book = make_book()
        self.payload["title"] = "Updated Book"
        res = self.client.put(self.update_url(book.pk), self.payload)
        book.refresh_from_db()
        serializer = BookSerializer(book, many=False)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(serializer.data, res.data)

    def test_update_book_can_admin_only(self):
        self.user.is_staff = False
        self.user.save()
        book = make_book()
        res = self.client.put(self.update_url(book.pk), self.payload)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class TestBookDelete(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = make_user(is_staff=True)
        self.client.force_authenticate(user=self.user)
        self.book = make_book()
        self.url = reverse("book-detail", kwargs={"pk": self.book.pk})

    def test_delete_book_can_admin_only(self):
        self.user.is_staff = False
        self.user.save()
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_cannot_delete_book_unauthorized_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_can_delete_book(self):
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())
