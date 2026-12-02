from django import forms
from django.forms import ModelForm

from inventory.models import InventoryItem
from mixins import ApprovedIngredientsMixin, ReadOnlyFormMixin


class InventoryItemForm(ApprovedIngredientsMixin, ModelForm):
    class Meta:
        model = InventoryItem
        exclude = ['created_at', 'updated_at', 'inventory']
        labels = {
            'ingredient': 'Add to your inventory',
            'quantity': 'Amount',
        }
        widgets = {
            'ingredient': forms.Select(),
            'quantity': forms.NumberInput(attrs={'placeholder': 'How much?'}),
            'unit': forms.Select(),
            'opened_on_date': forms.DateInput(attrs={'type': 'date'}),
            'expiration_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.TextInput(attrs={'placeholder': 'Optional notes...'}),
        }

class InventoryItemUpdateForm(ModelForm):
    quantity_change = forms.DecimalField(max_digits=6, decimal_places=2, label='Change quantity', required=False, widget=forms.NumberInput(attrs={'placeholder': 'e.g. 1.5 or -0.5'}))

    class Meta:
        model = InventoryItem
        exclude = ['created_at', 'updated_at', 'inventory', 'quantity', 'unit']

    def clean(self):
        cleaned_data = super().clean()
        quantity_change = cleaned_data.get('quantity_change') or 0
        new_quantity = self.instance.quantity + quantity_change

        if new_quantity < 0:
            raise forms.ValidationError("Quantity cannot be negative")

        return cleaned_data

class InventoryItemDeleteForm(ReadOnlyFormMixin, ModelForm):
    class Meta:
        model = InventoryItem
        exclude = ['created_at', 'updated_at', 'inventory']