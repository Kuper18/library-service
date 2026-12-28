from django.contrib.admin import ModelAdmin, register

from borrowing.models.borrowing import Borrowing


@register(Borrowing)
class BorrowingAdmin(ModelAdmin):
    pass
