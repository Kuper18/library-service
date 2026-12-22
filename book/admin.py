from django.contrib.admin import ModelAdmin, register

from book.models import Book


@register(Book)
class BookAdmin(ModelAdmin):
    pass
