from collections import defaultdict
from decimal import Decimal


from catalog.models import Ingredient
from inventory.models import InventoryItem, Inventory
from common.unit_conversion import convert_unit, unit_conversions, base_units


def get_available_quantity(inventory: Inventory, ingredient: Ingredient, unit: str):
    items = InventoryItem.objects.filter(inventory=inventory, ingredient=ingredient)

    total = Decimal('0')
    for item in items:
        if unit_conversions[unit][0] != unit_conversions[item.unit][0]:
            continue

        total += convert_unit(item.quantity, item.unit, unit)

    return total


def get_inventory_shortages(inventory: Inventory, batch_ingredients):
    requested = defaultdict(Decimal)

    for data in batch_ingredients:
        if data.get('DELETE') or not data.get('ingredient'):
            continue

        ingredient = data['ingredient']
        unit = data['unit']
        category = unit_conversions[unit][0]

        base_quantity = data['quantity'] * unit_conversions[unit][1]
        requested[(ingredient, category)] += base_quantity

    shortages = []

    for (ingredient, category), quantity in requested.items():
        base_unit = base_units[category]

        available_quantity = get_available_quantity(inventory, ingredient, base_unit)

        if available_quantity < quantity:
            shortages.append({
                'ingredient': ingredient,
                'requested': quantity,
                'available': available_quantity,
                'shortage': quantity - available_quantity,
                'unit': base_unit,
            })

    return shortages


def update_inventory(inventory: Inventory, batch_ingredients):
    requested = defaultdict(Decimal)

    for data in batch_ingredients:
        if data.get('DELETE') or not data.get('ingredient'):
            continue

        ingredient = data['ingredient']
        unit = data['unit']
        category = unit_conversions[unit][0]

        base_quantity = data['quantity'] * unit_conversions[unit][1]
        requested[(ingredient, category)] += base_quantity

    for (ingredient, category), quantity in requested.items():
        base_unit = base_units[category]

        items = InventoryItem.objects.select_for_update().filter(inventory=inventory, ingredient=ingredient, unit__in=[unit for unit, (unit_category, scale) in unit_conversions.items() if unit_category == category]).order_by('expiration_date', 'created_at')

        for item in items:
            if quantity <= 0:
                break

            item.quantity = convert_unit(item.quantity, item.unit, base_unit)
            if item.quantity <= quantity:
                quantity -= item.quantity
                item.quantity = Decimal('0')
            else:
                remaining = item.quantity - quantity
                item.quantity = convert_unit(remaining, base_unit, item.unit)
                quantity = Decimal('0')

            item.save(update_fields=['quantity'])
