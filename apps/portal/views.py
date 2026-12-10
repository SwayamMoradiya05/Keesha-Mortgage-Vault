from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from apps.portal.forms import ClientAuthenticationForm, ClientRegistrationForm


class ClientLoginView(LoginView):
    authentication_form = ClientAuthenticationForm
    template_name = 'registration/login.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        if not self.request.POST.get('remember_me'):
            self.request.session.set_expiry(0)
        return response


def register(request):
    if request.user.is_authenticated:
        return redirect('portal:dashboard')

    form = ClientRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Your client account has been created.')
        return redirect('portal:dashboard')

    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    return render(request, 'portal/dashboard.html')
