from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from catalog.models import Ingredient
from recipes.models import Recipe, RecipeIngredient



class RecipeIngredientSerializer(serializers.ModelSerializer):
    ingredient = serializers.PrimaryKeyRelatedField(queryset=Ingredient.objects.filter(status=Ingredient.StatusChoices.APPROVED))
    ingredient_name = serializers.CharField(source='ingredient.name', read_only=True)

    class Meta:
        model = RecipeIngredient
        fields = ['ingredient', 'ingredient_name', 'role', 'quantity', 'unit', 'stage', 'notes']


class RecipeSerializer(serializers.ModelSerializer):
    ingredients = RecipeIngredientSerializer(many=True, source='recipeingredient_set')

    class Meta:
        model = Recipe
        fields = ['pk', 'title', 'category', 'style', 'description', 'photo', 'primary_fermentation_days',
                  'secondary_fermentation_days', 'aging_days', 'target_abv', 'ingredients']

    @transaction.atomic
    def create(self, validated_data):
        ingredients_data = validated_data.pop('recipeingredient_set', [])
        recipe = super().create(validated_data)

        for ingredient_data in ingredients_data:
            RecipeIngredient.objects.create(recipe=recipe, **ingredient_data)

        return recipe

    @transaction.atomic
    def update(self, instance, validated_data):
        ingredients_data = validated_data.pop('recipeingredient_set', None)
        instance = super().update(instance, validated_data)

        if ingredients_data is not None:
            RecipeIngredient.objects.filter(recipe=instance).delete()
            for ingredient_data in ingredients_data:
                RecipeIngredient.objects.create(recipe=instance, **ingredient_data)

        return instance

    def validate(self, data):
        instance = self.instance or Recipe()

        for attr, value in data.items():
            if attr != 'recipeingredient_set':
                setattr(instance, attr, value)

        try:
            instance.clean()
        except ValidationError as err:
            raise serializers.ValidationError(err.messages)

        return data

class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ['id', 'name', 'categories', 'description', 'status']