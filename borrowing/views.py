from django.db import transaction
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from borrowing.models import Borrowing
from borrowing.serializers.borrowing import BorrowingSerializer
from borrowing.services import decrease_book_inventory


class BorrowingViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet,
):
    queryset = Borrowing.objects.all()
    serializer_class = BorrowingSerializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "list":
            if not self.request.user.is_staff:
                queryset = queryset.filter(user=self.request.user)

        return queryset

    @transaction.atomic
    def perform_create(self, serializer):
        book = serializer.validated_data["book"]
        decrease_book_inventory(book.pk)

        serializer.save(user=self.request.user)
