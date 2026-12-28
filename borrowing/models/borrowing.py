from django.db import models

from config import settings


class Borrowing(models.Model):
    borrow_date = models.DateField(auto_now_add=True)
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(
        null=True,
        blank=True,
    )
    book = models.ForeignKey(
        "book.Book",
        on_delete=models.PROTECT,
        related_name="borrowings",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="borrowings",
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    expected_return_date__gt=models.F("borrow_date")
                ),
                name="expected_return_after_borrow",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(actual_return_date__isnull=True)
                    | models.Q(actual_return_date__gte=models.F("borrow_date"))
                ),
                name="actual_return_after_borrow",
            ),
        ]

    def __str__(self):
        return (
            f"{self.borrow_date.strftime('%d/%m/%Y')} -"
            f"{self.expected_return_date.strftime('%d/%m/%Y')}"
        )
