from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError, PermissionDenied
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker


UserModel = get_user_model()

# Create your tests here.
class CatalogTests(TestCase):
    def setUp(self):
        self.user1 = baker.make(UserModel)
        self.user2 = baker.make(UserModel)
        self.moderator_group = Group.objects.get(name='Moderator')
        self.user2.groups.set([self.moderator_group])


    def test_ingredient_creation_without_selected_categories_raises_validation_error(self):
        ingredient = baker.make('catalog.Ingredient', categories=[])

        with self.assertRaises(ValidationError) as err:
            ingredient.full_clean()

        self.assertIn("At least one category must be selected", err.exception.messages)

    def test_ingredient_owner_cant_edit_approved_ingredient(self):
        ingredient = baker.make('catalog.Ingredient', submitted_by=self.user1, status='Pending')
        self.client.force_login(self.user1)

        self.client.post(f'/catalog/{ingredient.pk}/edit/', {'name': 'New Name', 'categories': ['Base']})
        ingredient.refresh_from_db()

        self.assertEqual(ingredient.name, 'New Name')
        self.assertEqual(ingredient.status, 'Pending')
        self.assertIn(ingredient.categories, [['Base']])

        ingredient.status = 'Approved'
        ingredient.save()
        response = self.client.post(f'/catalog/{ingredient.pk}/edit/', {'name': 'Newer Name', 'categories': ['Flavouring']})
        ingredient.refresh_from_db()

        self.assertEqual(ingredient.name, 'New Name')
        self.assertEqual(ingredient.status, 'Approved')
        self.assertNotIn(ingredient.categories, [['Flavouring']])
        self.assertEqual(response.status_code, 403)

    def test_regular_user_cant_approve_ingredient(self):
        ingredient = baker.make('catalog.Ingredient', submitted_by=self.user1, status='Pending')
        self.client.force_login(self.user1)

        response = self.client.post(reverse('catalog:ingredient-details', kwargs={'pk': ingredient.pk}), {'status': 'Approved'})
        ingredient.refresh_from_db()
        self.assertEqual(ingredient.status, 'Pending')

        self.client.force_login(self.user2)

        response = self.client.post(reverse('catalog:ingredient-details', kwargs={'pk': ingredient.pk}), {'status': 'Approved'})
        ingredient.refresh_from_db()
        self.assertEqual(ingredient.status, 'Approved')
