from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils.functional import cached_property
from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView

from batch_logs.forms import BatchIngredientFormSet, BatchForm, BatchDeleteForm, LogEntryForm, LogEntryDeleteForm, \
    FinalNotesForm, FinalNotesDeleteForm
from batch_logs.models import Batch, LogEntry, FinalNotes
from inventory.services import get_inventory_shortages, update_inventory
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
        return super().get_queryset().filter(owner=self.request.user)

class BatchDetailView(PublicOrIsOwnerQuerysetMixin, DetailView):
    model = Batch
    template_name = 'batch-logs/batch-details.html'
    context_object_name = 'batch'
    pk_url_kwarg = 'batch_pk'

class BatchCreateView(LoginRequiredMixin, CreateView):
    model = Batch
    template_name = 'batch-logs/batch-create.html'
    context_object_name = 'batch'
    form_class = BatchForm

    @cached_property
    def recipe(self):
        recipe_pk = self.kwargs.get('recipe_pk')
        return get_object_or_404(Recipe, pk=recipe_pk) if recipe_pk else None

    def get_initial_data(self):
        if self.recipe:

            initial_data = [{'ingredient': i.ingredient_id,
                             'quantity': i.quantity,
                             'unit': i.unit} for i in self.recipe.recipeingredient_set.all()]
        else:
            initial_data = []

        return initial_data


    def form_valid(self, form):
        formset = BatchIngredientFormSet(self.request.POST, instance=form.instance)

        if not formset.is_valid():
            context = self.get_context_data(formset=formset, form=form)
            return self.render_to_response(context)

        inventory = self.request.user.inventory

        with transaction.atomic():
            shortages = get_inventory_shortages(inventory, formset.cleaned_data)
            if shortages and not self.request.POST.get('confirm_shortages'):
                context = self.get_context_data(formset=formset, form=form, shortages=shortages, confirm_shortages=True)
                return self.render_to_response(context)

            self.object = form.save(commit=False)
            self.object.owner = self.request.user
            self.object.recipe = self.recipe
            self.object.save()
            formset.instance = self.object
            formset.save()
            update_inventory(inventory, formset.cleaned_data)


        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if 'formset' not in context:
            if self.request.method == 'POST':
                formset = BatchIngredientFormSet(self.request.POST, instance=self.object)
            else:
                initial_data = self.get_initial_data()
                formset = BatchIngredientFormSet(initial=initial_data)
            context.update({'formset': formset})

        return context

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'batch_pk': self.object.pk})




class BatchEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'owner'
    model = Batch
    template_name = 'batch-logs/batch-edit.html'
    context_object_name = 'batch'
    form_class = BatchForm
    pk_url_kwarg = 'batch_pk'

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'batch_pk': self.object.pk})


class BatchDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'owner'
    model = Batch
    template_name = 'batch-logs/batch-delete.html'
    form_class = BatchDeleteForm
    pk_url_kwarg = 'batch_pk'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs

    def get_success_url(self):
        return reverse('batch_logs:batch-list')

class LogEntryCreateView(LoginRequiredMixin, CreateView):
    model = LogEntry
    template_name = 'batch-logs/entry-create.html'
    context_object_name = 'entry'
    form_class = LogEntryForm

    @cached_property
    def batch(self):
        batch_pk = self.kwargs.get('batch_pk')
        return get_object_or_404(Batch, pk=batch_pk, owner=self.request.user)

    def form_valid(self, form):
        form.instance.batch = self.batch
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'batch_pk': self.batch.pk})

class LogEntryDetailView(PublicOrIsBatchOwnerQuerysetMixin, DetailView):
    model = LogEntry
    template_name = 'batch-logs/entry-details.html'
    pk_url_kwarg = 'log_pk'

    def get_queryset(self):
        return super().get_queryset().filter(batch_id=self.kwargs['batch_pk'])

class LogEntryEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'batch.owner'
    model = LogEntry
    template_name = 'batch-logs/entry-edit.html'
    context_object_name = 'entry'
    pk_url_kwarg = 'log_pk'
    form_class = LogEntryForm

    def get_success_url(self):
        return reverse('batch_logs:log-entry-details', kwargs={'log_pk': self.object.pk, 'batch_pk': self.object.batch.pk})


class LogEntryDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'batch.owner'
    model = LogEntry
    template_name = 'batch-logs/entry-delete.html'
    pk_url_kwarg = 'log_pk'
    form_class = LogEntryDeleteForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'batch_pk': self.object.batch.pk})

class FinalNotesCreateView(LoginRequiredMixin, CreateView):
    model = FinalNotes
    template_name = 'batch-logs/final-notes-create.html'
    context_object_name = 'final_notes'
    form_class = FinalNotesForm

    @cached_property
    def batch(self):
        batch_pk = self.kwargs.get('batch_pk')
        return get_object_or_404(Batch, pk=batch_pk, owner=self.request.user)

    def form_valid(self, form):
        if hasattr(self.batch, 'final_notes'):
            return redirect(self.get_success_url())

        form.instance.batch = self.batch
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'batch_pk': self.batch.pk})

class FinalNotesDetailView(PublicOrIsBatchOwnerQuerysetMixin, DetailView):
    model = FinalNotes
    template_name = 'batch-logs/final-notes-details.html'
    pk_url_kwarg = 'fn_pk'

    def get_queryset(self):
        return super().get_queryset().filter(batch_id=self.kwargs['batch_pk'])

class FinalNotesEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'batch.owner'
    model = FinalNotes
    template_name = 'batch-logs/final-notes-edit.html'
    context_object_name = 'final_notes'
    pk_url_kwarg = 'fn_pk'
    form_class = FinalNotesForm

    def get_success_url(self):
        return reverse('batch_logs:final-notes-details', kwargs={'fn_pk': self.object.pk, 'batch_pk': self.object.batch.pk})


class FinalNotesDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'batch.owner'
    model = FinalNotes
    template_name = 'batch-logs/final-notes-delete.html'
    pk_url_kwarg = 'fn_pk'
    form_class = FinalNotesDeleteForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs

    def get_success_url(self):
        return reverse('batch_logs:batch-details', kwargs={'batch_pk': self.object.batch.pk})
