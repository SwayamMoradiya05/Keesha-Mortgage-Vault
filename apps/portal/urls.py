from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from apps.portal import views
from apps.portal.forms import ClientPasswordResetForm

app_name = 'portal'

urlpatterns = [
    path('login/', views.ClientLoginView.as_view(), name='login'),
    path('register/', views.register, name='register'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('portal/', views.dashboard, name='dashboard'),
    path(
        'portal/documents/<int:document_id>/download/',
        views.download_document,
        name='download_document',
    ),
    path(
        'portal/documents/<int:document_id>/delete/',
        views.delete_document,
        name='delete_document',
    ),
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            form_class=ClientPasswordResetForm,
            template_name='registration/password_reset_form.html',
            email_template_name='registration/password_reset_email.html',
            subject_template_name='registration/password_reset_subject.txt',
            success_url=reverse_lazy('portal:password_reset_done'),
        ),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html',
        ),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html',
            success_url=reverse_lazy('portal:password_reset_complete'),
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html',
        ),
        name='password_reset_complete',
    ),
]
