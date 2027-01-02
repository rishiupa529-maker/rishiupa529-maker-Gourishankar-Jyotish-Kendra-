from urllib.parse import quote

from django.shortcuts import render
from django.contrib import messages
from .forms import BookingForm

WHATSAPP_NUMBER = '919981866396'


def _whatsapp_url(text):
    return f'https://wa.me/{WHATSAPP_NUMBER}?text={quote(text)}'


def booking_view(request):
    whatsapp_url = None
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            form.save()
            d = form.cleaned_data
            service_label = dict(BookingForm._meta.model.SERVICE_CHOICES).get(d['service'], d['service'])
            text = (
                'नई बुकिंग Submission:\n\n'
                f'नाम: {d["full_name"]}\n'
                f'फोन: {d["phone"]}\n'
                f'ईमेल: {d["email"] or "-"}\n'
                f'सेवा: {service_label}\n'
                f'तारीख: {d["preferred_date"]}\n'
                f'समय: {d["preferred_time"]}\n'
                f'जन्म विवरण: {d["birth_details"] or "-"}\n'
                f'संदेश: {d["message"] or "-"}'
            )
            whatsapp_url = _whatsapp_url(text)
            messages.success(request, 'बुकिंग दर्ज हो गई! अब WhatsApp पर भेजें बटन दबाकर details share करें।')
            return render(request, 'booking.html', {'form': BookingForm(), 'whatsapp_url': whatsapp_url})
    else:
        form = BookingForm()

    return render(request, 'booking.html', {'form': form, 'whatsapp_url': whatsapp_url})
