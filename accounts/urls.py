from django.contrib.auth.views import LogoutView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, \
    PasswordResetCompleteView, PasswordChangeView, PasswordChangeDoneView
from django.urls import path, include, reverse_lazy
from accounts import views
from accounts.views import IngredientSubmissionsView

app_name = 'accounts'

urlpatterns = [
    path('register/', views.RegisterAppUserView.as_view(), name='register'),
    path('login/', views.LoginAppUserView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/<int:pk>/', include([
        path('', views.ProfileDetailView.as_view(), name='details'),
        path('edit/', views.ProfileUpdateView.as_view(), name='edit'),
        path('delete/', views.ProfileDeleteView.as_view(), name='delete'),
        path('submissions/', IngredientSubmissionsView.as_view(), name='ingredient-submissions'),
    ])),
    path('password-reset/', PasswordResetView.as_view(template_name='accounts/password-reset.html', email_template_name='accounts/password-reset-email.html',subject_template_name='accounts/password-reset-subject.txt', success_url=reverse_lazy('accounts:password-reset-done')), name='password-reset'),
    path('password-reset/done/', PasswordResetDoneView.as_view(template_name='accounts/password-reset-done.html'), name='password-reset-done'),
    path('reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(template_name='accounts/password-reset-confirm.html', success_url=reverse_lazy('accounts:password-reset-complete')), name='password-reset-confirm'),
    path('reset/done/', PasswordResetCompleteView.as_view(template_name='accounts/password-reset-complete.html'), name='password-reset-complete'),
    path('password-change/', PasswordChangeView.as_view(template_name='accounts/password-change.html', success_url=reverse_lazy('accounts:password-change-done')), name='password-change'),
    path('password-change/done/', PasswordChangeDoneView.as_view(template_name='accounts/password-change-done.html'), name='password-change-done'),
]