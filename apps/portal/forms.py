from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, UserCreationForm


User = get_user_model()


class ClientAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email address',
        widget=forms.EmailInput(attrs={
            'autocomplete': 'email',
            'class': 'auth-input',
            'placeholder': 'you@example.com',
        }),
    )

    def clean_username(self):
        return self.cleaned_data['username'].lower()


class ClientRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=User._meta.get_field('first_name').max_length,
        label='First name',
        widget=forms.TextInput(attrs={
            'autocomplete': 'given-name',
            'class': 'auth-input',
            'placeholder': 'Alex',
        }),
    )
    last_name = forms.CharField(
        max_length=User._meta.get_field('last_name').max_length,
        label='Last name',
        widget=forms.TextInput(attrs={
            'autocomplete': 'family-name',
            'class': 'auth-input',
            'placeholder': 'Morgan',
        }),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'autocomplete': 'email',
            'class': 'auth-input',
            'placeholder': 'you@example.com',
        }),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ClientPasswordResetForm(PasswordResetForm):
    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()
