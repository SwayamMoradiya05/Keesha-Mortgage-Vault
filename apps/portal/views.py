from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.portal.forms import (
    ClientAuthenticationForm,
    ClientRegistrationForm,
    MortgageDocumentUploadForm,
)
from apps.portal.models import MortgageDocument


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
    form = MortgageDocumentUploadForm(owner=request.user)
    if request.method == 'POST':
        form = MortgageDocumentUploadForm(
            request.POST,
            request.FILES,
            owner=request.user,
        )
        if form.is_valid():
            form.save()
            messages.success(request, 'Document uploaded securely.')
            return redirect('portal:dashboard')

    documents = request.user.mortgage_documents.all()
    slot_details = []
    for slot, label in MortgageDocument.Slot.choices:
        slot_documents = [document for document in documents if document.slot == slot]
        required_count = 3 if slot == MortgageDocument.Slot.PAYSLIPS else 1
        slot_details.append({
            'value': slot,
            'label': label,
            'documents': slot_documents,
            'required_count': required_count,
            'complete': len(slot_documents) >= required_count,
        })

    complete_slots = sum(slot['complete'] for slot in slot_details)
    return render(request, 'portal/dashboard.html', {
        'form': form,
        'slot_details': slot_details,
        'complete_slots': complete_slots,
        'total_slots': len(slot_details),
    })


@login_required
def download_document(request, document_id):
    document = get_object_or_404(
        MortgageDocument,
        id=document_id,
        owner=request.user,
    )
    return FileResponse(
        document.file.open('rb'),
        as_attachment=True,
        filename=document.original_name,
    )


@login_required
@require_POST
def delete_document(request, document_id):
    document = get_object_or_404(
        MortgageDocument,
        id=document_id,
        owner=request.user,
    )
    document.delete()
    messages.success(request, 'Document removed from your vault.')
    return redirect('portal:dashboard')
