from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.urls import reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from rest_framework.reverse import reverse_lazy

from inventory.forms import InventoryItemForm, InventoryItemUpdateForm, InventoryItemDeleteForm
from inventory.models import InventoryItem
from mixins import CheckIsOwnerMixin


# Create your views here.
class InventoryListView(LoginRequiredMixin, ListView):
    model = InventoryItem
    template_name = 'inventory/inventory-list.html'
    context_object_name = 'items'
    ordering = ['-updated_at', '-created_at']

    def get_queryset(self):
        return InventoryItem.objects.filter(inventory__owner=self.request.user).select_related('ingredient')

class InventoryItemCreateView(LoginRequiredMixin, CreateView):
    model = InventoryItem
    template_name = 'inventory/inventory-item-add.html'
    context_object_name = 'item'
    form_class = InventoryItemForm

    def get_success_url(self):
        return reverse('inventory:inventory-list')

    def form_valid(self, form):
        form.instance.inventory = self.request.user.inventory
        return super().form_valid(form)

class InventoryItemUpdateView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'inventory.owner'
    model = InventoryItem
    template_name = 'inventory/inventory-item-update.html'
    context_object_name = 'item'
    form_class = InventoryItemUpdateForm

    def form_valid(self, form):
        self.object.quantity += form.cleaned_data['quantity_change'] or 0
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('inventory:inventory-list')

class InventoryItemDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'inventory.owner'
    model = InventoryItem
    template_name = 'inventory/inventory-item-delete.html'
    context_object_name = 'item'
    form_class = InventoryItemDeleteForm
    success_url = reverse_lazy('inventory:inventory-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs