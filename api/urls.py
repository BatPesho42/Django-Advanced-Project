from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from api.views import RecipeDetailAPIView, RecipeListCreateAPIView, IngredientDetailAPIView, IngredientListAPIView

app_name = 'api'

urlpatterns = [
    path('recipes/', include([
        path('', RecipeListCreateAPIView.as_view(), name='recipes'),
        path('<int:pk>/', RecipeDetailAPIView.as_view(), name='recipe-detail')
    ])),
    path('ingredients/', include([
        path('', IngredientListAPIView.as_view(), name='ingredient-list'),
        path('<int:pk>/', IngredientDetailAPIView.as_view(), name='ingredient-detail')
    ])),
    path('login/', TokenObtainPairView.as_view(), name='login-jwt'),
    path('token-refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]