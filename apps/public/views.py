from django.contrib import messages
from django.shortcuts import redirect, render

from apps.public.forms import GuideLeadForm


def home(request):
    return render(request, 'public/home.html')


def guides(request):
    form = GuideLeadForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST':
        if form.is_valid():
            lead = form.save()
            messages.success(
                request,
                f'Thanks, {lead.first_name}. Your request for {lead.get_guide_display()} has been received.',
            )
            return redirect('public:guides')

    return render(
        request,
        'public/guides.html',
        {
            'form': form,
            'open_capture_modal': request.method == 'POST' and form.errors,
        },
    )
