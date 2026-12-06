from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, UpdateView, DetailView, DeleteView, ListView

from accounts.forms import AppUserCreateForm, ProfileEditForm, ProfileDeleteForm
from accounts.models import Profile
from accounts.tasks import send_welcome_email
from catalog.models import Ingredient
from mixins import CheckIsOwnerMixin

# Create your views here.
UserModel = get_user_model()


class RegisterAppUserView(CreateView):
    model = UserModel
    form_class = AppUserCreateForm
    template_name = 'accounts/register-page.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        form_valid = super().form_valid(form)
        transaction.on_commit(lambda: send_welcome_email.delay(self.object.email, self.object.username))

        return form_valid


class LoginAppUserView(LoginView):
    template_name = 'accounts/login-page.html'


class ProfileDetailView(DetailView):
    model = Profile
    template_name = 'accounts/profile-details-page.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context.update({'recipes_count': self.object.user.recipes.count(),
                        'ingredients_count': self.object.user.ingredients.filter(status=Ingredient.StatusChoices.APPROVED).count(),
                        'comments_count': self.object.user.comments.count(),
                        })

        is_owner = self.request.user.is_authenticated and self.request.user == self.object.user

        if is_owner or self.object.display_recipes:
            context.update({'favorite_recipes': self.object.favorite_recipes.all().order_by('-created_at'), })

        if self.object.display_recipes:
            context.update({'own_recipes': self.object.user.recipes.all().order_by('-created_at'),})

        if self.object.display_ingredients:
            context.update({'own_ingredients': self.object.user.ingredients.filter(status=Ingredient.StatusChoices.APPROVED).order_by('-created_at'),})

        if self.object.display_comments:
            context.update({'own_comments': self.object.user.comments.all().order_by('-created_at'),})


        return context



class ProfileUpdateView(LoginRequiredMixin, CheckIsOwnerMixin, UpdateView):
    owner_field = 'user'
    model = Profile
    form_class = ProfileEditForm
    template_name = 'accounts/profile-edit-page.html'

    def get_success_url(self):
        return reverse('accounts:details', kwargs={'pk': self.object.pk})


class ProfileDeleteView(LoginRequiredMixin, CheckIsOwnerMixin, DeleteView):
    owner_field = 'user'
    model = UserModel
    form_class = ProfileDeleteForm
    success_url = reverse_lazy('accounts:login')
    template_name = 'accounts/profile-delete-page.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs


class IngredientSubmissionsView(LoginRequiredMixin, ListView):
    model = Ingredient
    template_name = 'accounts/profile-ingredient-submissions.html'
    ordering = ['-created_at']

    def get_queryset(self):
        return Ingredient.objects.filter(submitted_by=self.request.user)
