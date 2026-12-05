from django.shortcuts import render
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny

from api.permissions import IsOwnerOrReadOnly
from api.serializers import RecipeSerializer, IngredientSerializer
from catalog.models import Ingredient
from recipes.models import Recipe


# Create your views here.
class RecipeListCreateAPIView(ListCreateAPIView):
    queryset = Recipe.objects.all().prefetch_related('recipeingredient_set')
    serializer_class = RecipeSerializer
    filterset_fields = ['category']
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(recipe_author=self.request.user)

class RecipeDetailAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Recipe.objects.all().prefetch_related('recipeingredient_set')
    serializer_class = RecipeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

class IngredientListAPIView(ListAPIView):
    queryset = Ingredient.objects.all().filter(status=Ingredient.StatusChoices.APPROVED)
    serializer_class = IngredientSerializer
    permission_classes = [AllowAny]

class IngredientDetailAPIView(RetrieveAPIView):
    queryset = Ingredient.objects.all().filter(status=Ingredient.StatusChoices.APPROVED)
    serializer_class = IngredientSerializer
    permission_classes = [AllowAny]