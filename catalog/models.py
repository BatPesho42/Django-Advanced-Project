from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models

from mixins import TimestampMixin

UserModel = get_user_model()

class Ingredient(TimestampMixin):
    class CategoryChoices(models.TextChoices):
        BASE = "Base", "Base ingredient"
        FLAVOURING = "Flavouring", "Flavouring"
        FERMENTABLE = "Fermentable", "Fermentable"
        FERMENTATION_AGENT = "Fermentation Agent", "Fermentation agent"
        ADDITIVE = "Additive", "Additive"
        CLARIFYING_AGENT = "Clarifying Agent", "Clarifying agent"

    class StatusChoices(models.TextChoices):
        PENDING = "Pending", "Pending"
        APPROVED = "Approved", "Approved"
        REJECTED = "Rejected", "Rejected"

    name = models.CharField(max_length=50)
    categories = models.JSONField(default=list)
    description = models.TextField(blank=True, null=True)
    submitted_by = models.ForeignKey(UserModel, on_delete=models.SET_NULL, related_name='ingredients', blank=True, null=True)
    status = models.CharField(max_length=10, choices=StatusChoices.choices, default=StatusChoices.PENDING)
    reviewed_by = models.ForeignKey(UserModel, on_delete=models.SET_NULL, related_name='reviewed_ingredients', blank=True, null=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    reviewer_notes = models.TextField(blank=True, null=True)

    @property
    def category_labels(self):
        choices = dict(self.CategoryChoices.choices)
        labels = [choices.get(l, l) for l in self.categories]
        return labels

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()

        if self.categories == []:
            raise ValidationError("At least one category must be selected")

    class Meta:
        permissions = [
            ("approve_ingredient", "Can approve ingredients"),
        ]