from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from book.models import Author
from book.serializers import AuthorSerializer
from book.tests.test_book import make_author, make_user


class TestAuthorList(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = make_user()
        self.client.force_authenticate(user=self.user)
        self.url = reverse("author-list")

    def test_list_author_can_get_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.get(self.url)

        authors = Author.objects.all()
        serializer = AuthorSerializer(authors, many=True)

        self.assertEqual(serializer.data, res.data["results"])
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_list_book_can_get_authorized_user(self):
        res = self.client.get(self.url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_is_paginated_response(self):
        res = self.client.get(self.url)

        for key in ("next", "count", "previous", "results"):
            self.assertIn(key, res.data)


class TestAuthorCreate(TestAuthorList):
    def setUp(self):
        super().setUp()
        self.user.is_staff = True
        self.user.save()
        self.payload = {
            "first_name": "John",
            "last_name": "Doe",
        }

    def test_create_author_can_only_admin(self):
        self.user.is_staff = False
        self.user.save()
        res = self.client.post(self.url, self.payload)

        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_author_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.post(self.url, self.payload)

        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_author(self):
        res = self.client.post(self.url, self.payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Author.objects.filter(pk=res.data["id"]).exists())


class TestAuthorDetail(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = make_user(is_staff=True)
        self.client.force_authenticate(user=self.user)
        self.author = make_author()
        self.url = reverse("author-detail", kwargs={"pk": self.author.pk})
        self.payload = {
            "first_name": "John",
            "last_name": "Doe",
        }

    def test_update_author_can_only_admin(self):
        self.user.is_staff = False
        self.user.save()
        res = self.client.put(self.url, self.payload)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_author_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.put(self.url, self.payload)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_author(self):
        res = self.client.put(self.url, self.payload)
        self.author.refresh_from_db()
        serializer = AuthorSerializer(self.author, many=False)
        self.assertEqual(serializer.data, res.data)
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_delete_author_can_only_admin(self):
        self.user.is_staff = False
        self.user.save()
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_author_anonymous_user(self):
        self.client.force_authenticate(user=None)
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_author(self):
        author_id = self.author.pk
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Author.objects.filter(pk=author_id).exists())
