from django.db.models import F
from rest_framework.exceptions import ValidationError

from book.models import Book


def decrease_book_inventory(book_id):
    updated = Book.objects.filter(
        pk=book_id,
        inventory__gt=0,
    ).update(inventory=F("inventory") - 1)

    if not updated:
        raise ValidationError("Book is unavailable.")
