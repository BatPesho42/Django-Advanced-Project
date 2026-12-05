from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils import timezone

from accounts.models import Profile
from mixins import ReadOnlyFormMixin

UserModel = get_user_model()

class AppUserCreateForm(UserCreationForm):
    class Meta:
        model = UserModel
        fields = ('username', 'email', 'password1', 'password2')


class AppUserChangeForm(UserChangeForm):
    class Meta:
        model = UserModel
        fields = ('username', 'email')

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        exclude = ['user', 'favorite_recipes']
        labels = {'first_name': 'First Name',
                  'last_name': 'Last Name',
                  'date_of_birth': 'Date of Birth',
                  'biography': 'Biography',
                  'profile_picture': 'Profile Picture', }
        widgets = {'date_of_birth': forms.DateInput(attrs={'type': 'date', 'max': timezone.localdate().isoformat(),})}

class ProfileDeleteForm(ReadOnlyFormMixin, forms.ModelForm):
    class Meta:
        model = UserModel
        fields = ('username', 'email')