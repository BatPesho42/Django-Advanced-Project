from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView

from batch_logs.forms import BatchIngredientFormSet, BatchForm
from batch_logs.models import Batch, LogEntry, FinalNotes
from mixins import CheckIsOwnerMixin, PublicOrIsOwnerQuerysetMixin, PublicOrIsBatchOwnerQuerysetMixin
from recipes.models import Recipe


# Create your views here.
class BatchListView(LoginRequiredMixin, ListView):
    model = Batch
    template_name = 'batch-logs/batch-list.html'
    context_object_name = 'batches'
    ordering = ['-created_at', 'batch_name']
    paginate_by = 5

    def get_queryset(self):
        return Batch.objects.filter(owner=self.request.user)

class BatchDetailView(PublicOrIsOwnerQuerysetMixin, DetailView):
    model = Batch
    template_name = 'batch-logs/batch-details.html'
    context_object_name = 'batch'

class BatchCreateView(LoginRequiredMixin, CreateView):
    model = Batch
    template_name = 'batch-logs/batch-create.html'
    context_object_name = 'batch'
    form_class = BatchForm

    def get_initial_data(self):
        recipe_pk = self.kwargs.get('recipe_pk')

        if recipe_pk:
            recipe = get_object_or_404(Recipe, pk=recipe_pk)

            initial_data = [{'ingredient': i.ingredient_id,
                             'quantity': i.quantity,
                             'unit': i.unit} for i in recipe.recipeingredient_set.all()]
        else:
            initial_data = []

        return initial_data


    def form_valid(self, form):
        initial_data = self.get_initial_data()
        recipe_pk = self.kwargs.get('recipe_pk')
        formset = BatchIngredientFormSet(self.request.POST, initial=initial_data, instance=form.instance)

        if not formset.is_valid():
            context = self.get_context_data(formset=formset, form=form)
            return self.render_to_response(context)

        with transaction.atomic():
            self.object = form.save(commit=False)
            self.object.owner = self.request.user
            self.object.recipe = get_object_or_404(Recipe, pk=recipe_pk) if recipe_pk else None
            self.object.save()
            formset.instance = self.object
            formset.save()


        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        initial_data = self.get_initial_data()

        if 'formset' not in context:
            if self.request.method == 'POST':
                formset = BatchIngredientFormSet(self.request.POST, initial=initial_data, instance=self.object)
            else:
                formset = BatchIngredientFormSet(initial=initial_data)
            context.update({'formset': formset})

        return context

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'pk': self.object.pk})




class BatchEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'owner'
    model = Batch
    template_name = 'batch-logs/batch-edit.html'
    context_object_name = 'batch'

class BatchDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'owner'
    model = Batch
    template_name = 'batch-logs/batch-delete.html'

class LogEntryCreateView(LoginRequiredMixin, CreateView):
    model = LogEntry
    template_name = 'batch-logs/entry-create.html'
    context_object_name = 'entry'

class LogEntryDetailView(PublicOrIsBatchOwnerQuerysetMixin, DetailView):
    model = LogEntry
    template_name = 'batch-logs/entry-details.html'
    pk_url_kwarg = 'log_pk'

class LogEntryEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'batch.owner'
    model = LogEntry
    template_name = 'batch-logs/entry-edit.html'
    context_object_name = 'entry'
    pk_url_kwarg = 'log_pk'

class LogEntryDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'batch.owner'
    model = LogEntry
    template_name = 'batch-logs/entry-delete.html'
    pk_url_kwarg = 'log_pk'

class FinalNotesCreateView(LoginRequiredMixin, CreateView):
    model = FinalNotes
    template_name = 'batch-logs/final-notes-create.html'
    context_object_name = 'final_notes'

class FinalNotesDetailView(PublicOrIsBatchOwnerQuerysetMixin, DetailView):
    model = FinalNotes
    template_name = 'batch-logs/final-notes-details.html'
    pk_url_kwarg = 'fn_pk'

class FinalNotesEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'batch.owner'
    model = FinalNotes
    template_name = 'batch-logs/final-notes-edit.html'
    context_object_name = 'final_notes'
    pk_url_kwarg = 'fn_pk'


class FinalNotesDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'batch.owner'
    model = FinalNotes
    template_name = 'batch-logs/final-notes-delete.html'
    pk_url_kwarg = 'fn_pk'
