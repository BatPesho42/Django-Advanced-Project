from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.shortcuts import redirect
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

UserModel = get_user_model()

# Create your tests here.
class RecipeTests(TestCase):
    def setUp(self):
        self.user = baker.make(UserModel)
        self.user2 = baker.make(UserModel)

    def test_recipe_incompatible_category_and_style_validation_raises_validation_error(self):
        recipe = baker.make('recipes.Recipe', category='Wine', style='Lager')

        with self.assertRaises(ValidationError) as err:
            recipe.full_clean()

        self.assertIn("Wine must be red, white, rose or sparkling", err.exception.messages)

    def test_recipe_with_compatible_category_and_style_successfully_creates(self):
        recipe = baker.make('recipes.Recipe', category='Wine', style='Red Wine')
        self.assertTrue(recipe.pk)

    def test_add_and_remove_favorite_recipe_from_profile(self):
        recipe = baker.make('recipes.Recipe', recipe_author=self.user)
        self.client.force_login(self.user)

        self.client.post(reverse('recipes:toggle-favorite-recipe', kwargs={'pk': recipe.pk}))
        self.assertTrue(self.user.profile.favorite_recipes.filter(pk=recipe.pk).exists())

        self.client.post(reverse('recipes:toggle-favorite-recipe', kwargs={'pk': recipe.pk}))
        self.assertFalse(self.user.profile.favorite_recipes.filter(pk=recipe.pk).exists())

    def test_anonymous_user_cannot_create_recipe_and_is_redirected(self):
        redirect = self.client.get(reverse('recipes:recipe-create'))
        self.assertRedirects(redirect,f"{reverse('accounts:login')}?next=/recipes/create/")
        self.assertEqual(redirect.status_code, 302)

    def test_user_tries_to_opens_foreign_recipe_edit_page(self):
        recipe = baker.make('recipes.Recipe', recipe_author=self.user)
        self.client.force_login(self.user2)

        response = self.client.get(reverse('recipes:recipe-edit', kwargs={'pk': recipe.pk}))
        self.assertEqual(response.status_code, 403)