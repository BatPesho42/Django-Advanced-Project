from django.contrib.auth import get_user_model
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin, UserManager
from django.db import models


class User(AbstractBaseUser, PermissionsMixin):
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(unique=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()


UserModel = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(to=UserModel, on_delete=models.CASCADE, related_name="profile", primary_key=True)
    first_name = models.CharField(max_length=50, blank=True, null=True)
    last_name = models.CharField(max_length=100, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to="profile_pictures/", blank=True, null=True)
    biography = models.TextField(blank=True, null=True)
    display_recipes = models.BooleanField(default=True)
    display_ingredients = models.BooleanField(default=True)
    display_comments = models.BooleanField(default=True)
    favorite_recipes = models.ManyToManyField('recipes.Recipe', related_name='favorited_by', blank=True)