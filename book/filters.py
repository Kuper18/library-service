from django_filters import BaseInFilter, CharFilter, FilterSet

from book.models import Book


class NumberInFilter(BaseInFilter, CharFilter):
    pass


class BookFilter(FilterSet):
    title = CharFilter(field_name="title", lookup_expr="icontains")
    authors = NumberInFilter(field_name="authors__id", lookup_expr="in")

    class Meta:
        model = Book
        fields = ("title", "authors")
