from rest_framework import serializers

from book.models import Book


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = (
            "id",
            "author",
            "cover",
            "daily_fee",
            "title",
            "inventory",
        )
        read_only_fields = ("id",)
