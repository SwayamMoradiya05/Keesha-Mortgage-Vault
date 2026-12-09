from django import forms

from apps.public.models import GuideLead


class GuideLeadForm(forms.ModelForm):
    class Meta:
        model = GuideLead
        fields = ('first_name', 'email', 'guide')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'autocomplete': 'given-name',
                'class': 'guide-form-input',
                'placeholder': 'e.g. Alex',
            }),
            'email': forms.EmailInput(attrs={
                'autocomplete': 'email',
                'class': 'guide-form-input',
                'placeholder': 'you@example.com',
            }),
            'guide': forms.HiddenInput(),
        }
