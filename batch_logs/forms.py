from django.forms import ModelForm, inlineformset_factory
from django import forms

from batch_logs.models import Batch, BatchIngredient, LogEntry, FinalNotes
from mixins import ApprovedIngredientsMixin, ReadOnlyFormMixin


class BatchForm(ModelForm):
    class Meta:
        model = Batch
        exclude = ['created_at', 'updated_at', 'owner', 'recipe', 'recipe_snapshot']
        labels = {'batch_name': 'Batch name',
                  'started_on': 'Start date',
                  'finished_on': 'Finish date',
                  'is_public': 'Share publicly',
                  }
        help_texts = {'is_public': 'Making this batch public allows everyone to view its ingredients, brewing log entries and final notes.'}
        widgets = {'batch_name': forms.TextInput(attrs={'placeholder': 'Batch Name'}),
                   'status': forms.Select(),
                   'started_on': forms.DateInput(attrs={'type': 'date'}),
                   'finished_on': forms.DateInput(attrs={'type': 'date'}),
                   'notes': forms.Textarea(attrs={'placeholder': 'Optional notes...'}),
                   'is_public': forms.CheckboxInput(),
                   }

class BatchIngredientForm(ApprovedIngredientsMixin, ModelForm):
    class Meta:
        model = BatchIngredient
        exclude = ['batch']
        labels = {'ingredient': 'Ingredient',
                  'quantity': 'Amount',
                  'unit': 'Unit',
                  }
        widgets = {'ingredient': forms.Select(),
                   'quantity': forms.NumberInput(attrs={'placeholder': 'How much?'}),
                   'unit': forms.Select(),
                   }

BatchIngredientFormSet = inlineformset_factory(Batch, BatchIngredient, form=BatchIngredientForm, extra=12, can_delete=True)

class LogEntryForm(ModelForm):
    class Meta:
        model = LogEntry
        exclude = ['batch', 'created_at', 'updated_at']

class BatchDeleteForm(ReadOnlyFormMixin, ModelForm):
    class Meta:
        model = Batch
        exclude = ['created_at', 'updated_at', 'owner', 'recipe', 'recipe_snapshot']

class LogEntryDeleteForm(ReadOnlyFormMixin, ModelForm):
    class Meta:
        model = LogEntry
        exclude = ['batch', 'created_at', 'updated_at']

class FinalNotesForm(ModelForm):
    class Meta:
        model = FinalNotes
        exclude = ['batch']

class FinalNotesDeleteForm(ReadOnlyFormMixin, ModelForm):
    class Meta:
        model = FinalNotes
        exclude = ['batch']