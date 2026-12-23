from rest_framework import serializers

from book.models import Author


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = (
            "id",
            "first_name",
            "last_name",
            "full_name",
        )
        read_only_fields = ("id", "full_name")
