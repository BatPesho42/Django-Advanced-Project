from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker
from rest_framework.test import APIClient

from recipes.models import Recipe


UserModel = get_user_model()

# Create your tests here.
class ApiTests(TestCase):
    def setUp(self):
        self.user1 = baker.make(UserModel)
        self.user2 = baker.make(UserModel)
        self.client = APIClient()

    def test_anonymous_user_tries_to_create_recipe_raises_401_unauthorized(self):
        recipe_count = Recipe.objects.count()

        response = self.client.post(reverse('api:recipes'), {})

        self.assertEqual(response.status_code, 401)
        self.assertEqual(recipe_count, Recipe.objects.count())

    def test_user_tries_to_patch_foreign_recipe_raises_403_forbidden(self):
        recipe = baker.make('recipes.Recipe', recipe_author=self.user2)
        self.client.force_authenticate(user=self.user1)

        response = self.client.patch(reverse('api:recipe-detail', kwargs={'pk': recipe.pk}), {'title': 'New Title'})

        self.assertEqual(response.status_code, 403)
        self.assertNotEqual(recipe.title, 'New Title')

    def test_ingredient_list_returns_only_approved_ingredients(self):
        baker.make('catalog.Ingredient', status='Approved')
        baker.make('catalog.Ingredient', status='Pending')

        response = self.client.get(reverse('api:ingredient-list'))

        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['status'], 'Approved')