from operator import attrgetter

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.handlers.exception import response_for_exception
from django.db import models
from django import forms
from django.db.models import Q
from django.urls import reverse


UserModel = get_user_model()


class TimestampMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ReadOnlyFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.disabled = True


class CommentViewMixin:
    def get_queryset(self):
        qs = super().get_queryset().filter(recipe__pk=self.kwargs['pk'])
        return qs

    def get_success_url(self):
        return reverse('recipes:recipe-details', kwargs={'pk': self.object.recipe.pk})


class CheckIsOwnerMixin(UserPassesTestMixin):
    owner_field = 'user'

    def test_func(self):
        obj = self.get_object()

        if isinstance(obj, UserModel):
            return obj.pk == self.request.user.pk

        owner = attrgetter(self.owner_field)(obj)

        return owner == self.request.user

class CheckIsModeratorMixin(CheckIsOwnerMixin):
    permission_required = None

    def test_func(self):
        return self.request.user.has_perm(self.permission_required) or self.request.user.is_superuser or super().test_func()


class ApprovedIngredientsMixin:
    def __init__(self, *args, **kwargs):
        from catalog.models import Ingredient
        super().__init__(*args, **kwargs)
        self.fields['ingredient'].queryset = Ingredient.objects.filter(status=Ingredient.StatusChoices.APPROVED)

class PublicOrIsOwnerQuerysetMixin:
    public_field = 'is_public'
    owner_field = 'owner'

    def get_queryset(self):
        queryset = super().get_queryset()

        public_filter = {self.public_field: True}

        if self.request.user.is_authenticated:
            owner_filter = {self.owner_field: self.request.user}
            return queryset.filter(Q(**public_filter) | Q(**owner_filter))

        return queryset.filter(**public_filter)

class PublicOrIsBatchOwnerQuerysetMixin(PublicOrIsOwnerQuerysetMixin):
    public_field = 'batch__is_public'
    owner_field = 'batch__owner'