from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import ProtectedError, Q
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView

from catalog.forms import IngredientForm
from catalog.models import Ingredient
from catalog.tasks import send_ingredient_review_email
from mixins import CheckIsModeratorMixin, CheckIsOwnerMixin


# Create your views here.
class IngredientCreateView(LoginRequiredMixin, CreateView):
    model = Ingredient
    success_url = reverse_lazy('catalog:ingredient-list')
    form_class = IngredientForm
    template_name = 'catalog/ingredient-create.html'
    context_object_name = 'ingredient'

    def form_valid(self, form):
        form.instance.submitted_by = self.request.user
        return super().form_valid(form)

class IngredientEditView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    permission_required = 'catalog.change_ingredient'
    owner_field = 'submitted_by'
    model = Ingredient
    success_url = reverse_lazy('catalog:ingredient-list')
    form_class = IngredientForm
    template_name = 'catalog/ingredient-edit.html'
    context_object_name = 'ingredient'

    def test_func(self):
        return self.request.user.has_perm(self.permission_required) or (super().test_func() and self.get_object().status == Ingredient.StatusChoices.PENDING)


class IngredientDeleteView(LoginRequiredMixin, CheckIsModeratorMixin, DeleteView):
    permission_required = 'catalog.delete_ingredient'
    owner_field = 'submitted_by'
    model = Ingredient
    success_url = reverse_lazy('catalog:ingredient-list')
    template_name = 'catalog/ingredient-delete.html'
    context_object_name = 'ingredient'

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, 'Cannot delete ingredient that is used in a recipe.')
            return redirect('catalog:ingredient-details', pk=self.object.pk)


class IngredientListView(ListView):
    model = Ingredient
    template_name = 'catalog/ingredient-list.html'
    context_object_name = 'ingredients'

    def get_queryset(self):
        if self.request.user.has_perm('catalog.approve_ingredient'):
            qs = Ingredient.objects.filter(status__in=([Ingredient.StatusChoices.APPROVED, Ingredient.StatusChoices.PENDING]))

        elif self.request.user.is_authenticated:
            qs = Ingredient.objects.filter(Q(status=Ingredient.StatusChoices.APPROVED) | Q(submitted_by=self.request.user, status=Ingredient.StatusChoices.PENDING))

        else:
            qs = Ingredient.objects.filter(status=Ingredient.StatusChoices.APPROVED)


        category = self.request.GET.get('category')

        if category in Ingredient.CategoryChoices.values:
            qs = qs.filter(categories__icontains=category)

        return qs

class IngredientDetailView(DetailView):
    model = Ingredient
    template_name = 'catalog/ingredient-details.html'
    context_object_name = 'ingredient'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        if not self.request.user.has_perm('catalog.approve_ingredient'):
            messages.error(self.request, 'You are not authorized to review this ingredient.')
            return redirect('catalog:ingredient-details', pk=self.object.pk)

        new_status = request.POST.get('status')

        if new_status not in [Ingredient.StatusChoices.APPROVED, Ingredient.StatusChoices.REJECTED]:
            messages.error(self.request, 'Invalid status.')
            return redirect('catalog:ingredient-details', pk=self.object.pk)

        reviewer_notes = request.POST.get('reviewer_notes', '').strip()
        self.object.reviewer_notes = reviewer_notes
        self.object.status = new_status
        self.object.reviewed_by = self.request.user
        self.object.reviewed_at = timezone.now()
        self.object.save()

        if self.object.submitted_by:
            transaction.on_commit(lambda: send_ingredient_review_email.delay(
            self.object.submitted_by.email,
            self.object.submitted_by.username,
            self.object.name,
            self.object.status,
            self.object.reviewer_notes))

        return redirect('catalog:ingredient-details', pk=self.object.pk)

