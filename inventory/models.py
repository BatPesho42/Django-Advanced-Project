from django.contrib.auth import get_user_model
from django.db import models

from mixins import TimestampMixin
from recipes.models import RecipeIngredient
from validators import validate_positive

UserModel = get_user_model()

# Create your models here.
class Inventory(TimestampMixin):
    owner = models.OneToOneField(UserModel, on_delete=models.CASCADE, related_name='inventory')


class InventoryItem(TimestampMixin):
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='items')
    ingredient = models.ForeignKey('catalog.Ingredient', on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=6, decimal_places=2, validators=[validate_positive])
    unit = models.CharField(max_length=5, choices=RecipeIngredient.UnitChoices.choices)
    opened_on_date = models.DateField(blank=True, null=True)
    expiration_date = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    expiration_reminder_sent = models.BooleanField(default=False)