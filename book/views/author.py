from rest_framework import viewsets

from book.models import Author
from book.serializers import AuthorSerializer
from shared.paginations import PageNumberPagination
from shared.permissions import IsAdminOrReadOnly


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = (IsAdminOrReadOnly,)
    pagination_class = PageNumberPagination
