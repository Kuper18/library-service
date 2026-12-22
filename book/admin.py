from django.contrib.admin import ModelAdmin, register

from book.models import Author, Book


@register(Book)
class BookAdmin(ModelAdmin):
    pass


@register(Author)
class AuthorAdmin(ModelAdmin):
    pass
