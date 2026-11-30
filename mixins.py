from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db import models
from django import forms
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
    def test_func(self):
        obj = self.get_object()

        if isinstance(obj, UserModel):
            return self.request.user.pk == obj.pk

        return self.request.user.pk == obj.user_id