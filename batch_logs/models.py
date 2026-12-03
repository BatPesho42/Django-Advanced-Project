from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from mixins import TimestampMixin
from recipes.models import RecipeIngredient
from validators import validate_positive

UserModel = get_user_model()

# Create your models here.
class Batch(TimestampMixin):
    class BatchStatusChoices(models.TextChoices):
        PLANNING = "Planning", "Planning"
        BREWING = "Brewing", "Brewing"
        FERMENTING = "Fermenting", "Fermenting"
        AGING = "Aging", "Aging"
        COMPLETED = "Completed", "Completed"
        CANCELLED = "Cancelled", "Cancelled"

    owner = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name='batches')
    recipe = models.ForeignKey('recipes.Recipe', on_delete=models.SET_NULL, related_name='batches', blank=True, null=True)
    batch_name = models.CharField(max_length=200)
    status = models.CharField(max_length=10, choices=BatchStatusChoices.choices, default=BatchStatusChoices.PLANNING)
    started_on = models.DateField(blank=True, null=True)
    finished_on = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    is_public = models.BooleanField(default=False)
    recipe_snapshot = models.JSONField(default=dict, blank=True)


class BatchIngredient(models.Model):
    batch = models.ForeignKey('Batch', on_delete=models.CASCADE, related_name='ingredients')
    ingredient = models.ForeignKey('catalog.Ingredient', on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=6, decimal_places=2, validators=[validate_positive])
    unit = models.CharField(max_length=5, choices=RecipeIngredient.UnitChoices.choices)


class LogEntry(TimestampMixin):
    batch = models.ForeignKey('Batch', on_delete=models.CASCADE, related_name='logs')
    day = models.PositiveIntegerField()
    title = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    gravity = models.DecimalField(max_digits=4, decimal_places=3, blank=True, null=True)
    brix = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    temperature = models.DecimalField(max_digits=3, decimal_places=1, blank=True, null=True)
    pressure = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    photo = models.ImageField(upload_to="batch_logs/", blank=True, null=True)

class FinalNotes(models.Model):
    batch = models.OneToOneField('Batch', on_delete=models.CASCADE, related_name='final_notes')
    appearance = models.TextField(blank=True, null=True)
    aroma = models.TextField(blank=True, null=True)
    flavour = models.TextField(blank=True, null=True)
    mouthfeel = models.TextField(blank=True, null=True)
    rating = models.PositiveIntegerField(validators=[MaxValueValidator(5), MinValueValidator(1)], null=True, blank=True)
    final_abv = models.DecimalField(max_digits=3, decimal_places=1, validators=[validate_positive], null=True, blank=True)
    photo = models.ImageField(upload_to="final_notes/", blank=True, null=True)
    notes = models.TextField(blank=True, null=True)