from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, UserCreationForm

from apps.portal.models import MortgageDocument
from apps.portal.validators import validate_mortgage_document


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


class MortgageDocumentUploadForm(forms.ModelForm):
    class Meta:
        model = MortgageDocument
        fields = ('slot', 'file')
        widgets = {
            'slot': forms.Select(attrs={'class': 'vault-form-input'}),
            'file': forms.FileInput(attrs={
                'class': 'vault-file-input',
                'accept': '.pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png',
            }),
        }

    def __init__(self, *args, owner, **kwargs):
        super().__init__(*args, **kwargs)
        self.owner = owner
        self.fields['file'].validators.append(validate_mortgage_document)

    def clean(self):
        cleaned_data = super().clean()
        slot = cleaned_data.get('slot')

        if (
            slot == MortgageDocument.Slot.PAYSLIPS
            and self.owner.mortgage_documents.filter(slot=slot).count() >= 3
        ):
            raise forms.ValidationError(
                "You can upload up to three payslips in this slot."
            )

        return cleaned_data

    def save(self, commit=True):
        document = super().save(commit=False)
        document.owner = self.owner
        document.original_name = document.file.name
        document.file_size = document.file.size
        if commit:
            document.save()
        return document
