from rest_framework import viewsets

from book.models import Book
from book.serializers import BookSerializer
from book.serializers.book import BookListSerializer
from shared.paginations import PageNumberPagination
from shared.permissions import IsAdminOrReadOnly


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    permission_classes = (IsAdminOrReadOnly,)
    pagination_class = PageNumberPagination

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
