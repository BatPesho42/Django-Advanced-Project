from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from common.unit_conversion import convert_unit
from inventory.services import get_available_quantity, get_inventory_shortages, update_inventory

# Create your tests here.
UserModel = get_user_model()

class UnitConversionTests(TestCase):
    def test_convert_kg_to_g_should_return_correct_value(self):
        result = convert_unit(Decimal('10'), 'kg', 'g')
        self.assertEqual(result, Decimal('10000'))

    def test_convert_kg_to_ml_should_raise_error(self):
        with self.assertRaises(ValueError):
            convert_unit(Decimal('10'), 'kg', 'ml')

    def test_available_quantity_with_different_units_sum(self):
        user = baker.make(UserModel)
        inventory = user.inventory
        ingredient = baker.make('catalog.Ingredient')

        baker.make('inventory.InventoryItem', inventory=inventory, ingredient=ingredient, quantity=Decimal('1.0'), unit='kg')
        baker.make('inventory.InventoryItem', inventory=inventory, ingredient=ingredient, quantity=Decimal('500.0'), unit='g')

        result = get_available_quantity(inventory, ingredient, 'g')
        self.assertEqual(result, Decimal('1500.0'))

    def test_get_inventory_shortages_request_more_ingredient_quantity_than_is_available_in_inventory(self):
        user = baker.make(UserModel)
        inventory = user.inventory
        ingredient = baker.make('catalog.Ingredient')

        baker.make('inventory.InventoryItem', inventory=inventory, ingredient=ingredient, quantity=Decimal('500.0'), unit='g')
        batch_ingredients = [{
            'ingredient': ingredient,
            'quantity': Decimal('800.0'),
            'unit': 'g'
        }]

        shortages = get_inventory_shortages(inventory, batch_ingredients)
        self.assertEqual(shortages, [{'ingredient': ingredient, 'requested': Decimal('800.0'), 'available': Decimal('500.0'), 'shortage': Decimal('300.0'), 'unit': 'g'}])

    def test_update_inventory_ingredient_with_nearest_expiration_date_is_used_first_from_inventory(self):
        user = baker.make(UserModel)
        inventory = user.inventory
        ingredient = baker.make('catalog.Ingredient')

        ing_1 = baker.make('inventory.InventoryItem', inventory=inventory, ingredient=ingredient, quantity=Decimal('500.0'), unit='g', expiration_date=date(2026, 12, 10))
        ing_2 = baker.make('inventory.InventoryItem', inventory=inventory, ingredient=ingredient, quantity=Decimal('500.0'), unit='g', expiration_date=date(2027, 12, 11))

        batch_ingredients = [{
            'ingredient': ingredient,
            'quantity': Decimal('600.0'),
            'unit': 'g'
        }]

        update_inventory(inventory, batch_ingredients)

        ing_1.refresh_from_db()
        ing_2.refresh_from_db()

        self.assertEqual(ing_1.quantity, Decimal('0'))
        self.assertEqual(ing_2.quantity, Decimal('400.0'))


class InventoryItemUpdateTests(TestCase):
    def setUp(self):
            self.user = baker.make(UserModel)
            self.inventory = self.user.inventory
            self.ingredient = baker.make('catalog.Ingredient')

    def test_update_inventory_item_with_positive_quantity_should_add_quantity(self):
            item = baker.make('inventory.InventoryItem', inventory=self.inventory, ingredient=self.ingredient, quantity=Decimal('5.0'), unit='kg')
            self.client.force_login(self.user)

            response = self.client.post(reverse('inventory:inventory-item-update', kwargs={'pk': item.pk}), {'ingredient': self.ingredient.pk,'quantity_change': Decimal('1.5')})

            item.refresh_from_db()
            self.assertEqual(response.status_code, 302)
            self.assertEqual(item.quantity, Decimal('6.5'))

    def test_update_inventory_item_with_negative_quantity_should_subtract_quantity(self):
            item = baker.make('inventory.InventoryItem', inventory=self.inventory, ingredient=self.ingredient, quantity=Decimal('5.0'), unit='kg')
            self.client.force_login(self.user)

            response = self.client.post(reverse('inventory:inventory-item-update', kwargs={'pk': item.pk}), {'ingredient': self.ingredient.pk,'quantity_change': Decimal('-1.5')})

            item.refresh_from_db()
            self.assertEqual(response.status_code, 302)
            self.assertEqual(item.quantity, Decimal('3.5'))

    def test_update_inventory_item_raises_error_if_quantity_is_negative(self):
        item = baker.make('inventory.InventoryItem', inventory=self.inventory, ingredient=self.ingredient, quantity=Decimal('5.0'), unit='kg')
        self.client.force_login(self.user)

        response = self.client.post(reverse('inventory:inventory-item-update', kwargs={'pk': item.pk}),{'ingredient': self.ingredient.pk, 'quantity_change': Decimal('-5.1')})

        item.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertIn('Quantity cannot be negative', response.context['form'].non_field_errors())
        self.assertEqual(item.quantity, Decimal('5.0'))