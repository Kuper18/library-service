from django.core.validators import MinValueValidator
from django.db import models


class Book(models.Model):
    class Cover(models.TextChoices):
        SOFT = "SOFT"
        HARD = "HARD"

    title = models.CharField(max_length=100)
    inventory = models.PositiveIntegerField(validators=[MinValueValidator(0)])
    daily_fee = models.DecimalField(max_digits=5, decimal_places=2)
    authors = models.ManyToManyField(
        "Author",
        related_name="books",
    )
    cover = models.CharField(max_length=4, choices=Cover)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title
