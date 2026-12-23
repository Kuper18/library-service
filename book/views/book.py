from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets

from book.filters import BookFilter
from book.models import Book
from book.serializers import BookSerializer
from book.serializers.book import BookListSerializer
from shared.paginations import PageNumberPagination
from shared.permissions import IsAdminOrReadOnly


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    permission_classes = (IsAdminOrReadOnly,)
    pagination_class = PageNumberPagination
    filter_backends = (DjangoFilterBackend,)
    filterset_class = BookFilter

    def get_serializer_class(self):
        serializer = BookListSerializer

        if self.action in ("create", "update", "partial_update"):
            serializer = BookSerializer

        return serializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action in ("list", "retrieve"):
            queryset = queryset.prefetch_related("authors")

        return queryset
