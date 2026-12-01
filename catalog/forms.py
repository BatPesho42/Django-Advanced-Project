from django.forms import ModelForm
from django import forms

from catalog.models import Ingredient


class IngredientForm(ModelForm):
    categories = forms.MultipleChoiceField(choices=Ingredient.CategoryChoices.choices, widget=forms.CheckboxSelectMultiple, label='Categories')

    class Meta:
        model = Ingredient
        exclude = ['created_at', 'updated_at', 'submitted_by', 'status', 'reviewed_by', 'reviewed_at', 'reviewer_notes']
        labels = {'name': 'Ingredient Name',
                  'description': 'Ingredient Description'}
        widgets = {"name": forms.TextInput(attrs={'placeholder': 'Ingredient Name'}),
                   "description": forms.Textarea(attrs={'placeholder': 'Tell us about this ingredient...'}),
                   'categories': forms.CheckboxSelectMultiple(),
                   }


class IngredientReviewForm(ModelForm):
    class Meta:
        model = Ingredient
        fields = ['status', 'reviewer_notes']