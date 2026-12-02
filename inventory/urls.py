from django.urls import path, include

from inventory.views import InventoryListView, InventoryItemCreateView, InventoryItemUpdateView, InventoryItemDeleteView

app_name = 'inventory'

urlpatterns = [
    path('', InventoryListView.as_view(), name='inventory-list'),
    path('create/', InventoryItemCreateView.as_view(), name='inventory-item-add'),
    path('<int:pk>/', include([
        path('edit/', InventoryItemUpdateView.as_view(), name='inventory-item-update'),
        path('delete/', InventoryItemDeleteView.as_view(), name='inventory-item-delete'),
    ]))
]