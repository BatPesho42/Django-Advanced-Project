from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.db.models import Avg
from django.http import request, HttpRequest, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.decorators.http import require_POST
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from common.forms import CommentForm
from mixins import CheckIsOwnerMixin, CheckIsModeratorMixin

from recipes.forms import RecipeForm, RecipeIngredientFormSet, RecipeDeleteForm
from recipes.models import Recipe


# Create your views here.
class RecipeListView(ListView):
    model = Recipe
    template_name = 'recipes/recipe-list.html'
    context_object_name = 'recipes'
    ordering = [ 'category' ,'-created_at']
    paginate_by = 6

    def get_queryset(self):
        qs = super().get_queryset().annotate(average_rating=Avg('comments__rating'))

        min_rating = self.request.GET.get('min_rating')
        if min_rating and min_rating.isdigit():
            min_rating = int(min_rating)

            if 1 <= min_rating <= 5:
                qs = qs.filter(average_rating__gte=min_rating)

        recipe_category = self.request.GET.get('category')
        if recipe_category:
            qs = qs.filter(category=recipe_category)

        recipe_style = self.request.GET.get('style')
        if recipe_style:
            qs = qs.filter(style=recipe_style)

        return qs

class RecipeDetailView(DetailView):
    model = Recipe
    template_name = 'recipes/recipe-details.html'
    context_object_name = 'recipe'

    def get_queryset(self):
        return Recipe.objects.filter(pk=self.kwargs['pk']).prefetch_related('comments')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if 'comment_form' not in context:
            context['comment_form'] = CommentForm()

        if self.request.user.is_authenticated:
            context['is_favorite'] = self.object.favorited_by.filter(pk=self.request.user.profile.pk).exists()
        else:
            context['is_favorite'] = False

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST, request.FILES)

        if not request.user.is_authenticated:
            return redirect_to_login(self.request.get_full_path(), login_url=reverse('accounts:login'))

        if form.is_valid():
            comment = form.save(commit=False)
            comment.recipe = self.object
            comment.author = request.user
            comment.save()
            return redirect('recipes:recipe-details', pk=self.object.pk)

        context = self.get_context_data(comment_form=form)
        return self.render_to_response(context)

@login_required
@require_POST
def toggle_favorite_view(request: HttpRequest, pk: int) -> HttpResponseRedirect:
    recipe = get_object_or_404(Recipe, pk=pk)
    favorites = request.user.profile.favorite_recipes

    if favorites.filter(pk=recipe.pk).exists():
        favorites.remove(recipe)
    else:
        favorites.add(recipe)

    return redirect('recipes:recipe-details', pk=recipe.pk)

class RecipeCreateView(LoginRequiredMixin, CreateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe-create.html'
    context_object_name = 'recipe'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if 'formset' not in context:
            if self.request.method == 'POST':
                formset = RecipeIngredientFormSet(self.request.POST)
            else:
                formset = RecipeIngredientFormSet()
            context.update({'formset': formset})

        return context

    def form_valid(self, form):
        formset = RecipeIngredientFormSet(self.request.POST)

        if not formset.is_valid():
            context = self.get_context_data(formset=formset, form=form)
            return self.render_to_response(context)

        with transaction.atomic():
            self.object = form.save(commit=False)
            self.object.recipe_author = self.request.user
            self.object.save()
            formset.instance = self.object
            formset.save()

        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse('recipes:recipe-details', kwargs={'pk': self.object.pk})

class RecipeEditView(LoginRequiredMixin, CheckIsModeratorMixin, UpdateView):
    permission_required = 'recipes.change_recipe'
    owner_field = 'recipe_author'
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe-edit.html'
    context_object_name = 'recipe'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if 'formset' not in context:
            recipe = self.object
            if self.request.method == 'POST':
                formset = RecipeIngredientFormSet(self.request.POST, instance=recipe)

            else:
                formset = RecipeIngredientFormSet(instance=recipe)

            context.update({'formset': formset})

        return context

    def form_valid(self, form):
        formset = RecipeIngredientFormSet(self.request.POST, instance=self.object)
        if not formset.is_valid():
            context = self.get_context_data(formset=formset, form=form)
            return self.render_to_response(context)

        with transaction.atomic():
            self.object = form.save()
            formset.save()

        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse('recipes:recipe-details', kwargs={'pk': self.object.pk})

class RecipeDeleteView(LoginRequiredMixin, CheckIsModeratorMixin,DeleteView):
    permission_required = 'recipes.delete_recipe'
    owner_field = 'recipe_author'
    model = Recipe
    form_class = RecipeDeleteForm
    success_url = reverse_lazy('recipes:recipe-list')
    template_name = 'recipes/recipe-delete.html'
    context_object_name = 'recipe'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs