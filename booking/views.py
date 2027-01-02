from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.models import LogEntry, ADDITION
from django.contrib.auth import get_user_model
from .forms import BookingForm
from .models import Booking

def booking_view(request):
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save()
            try:
                user = (
                    get_user_model().objects.filter(is_superuser=True).first()
                    or get_user_model().objects.first()
                )
                if user:
                    LogEntry.objects.log_actions(
                        user_id=user.pk,
                        queryset=Booking.objects.filter(pk=booking.pk),
                        action_flag=ADDITION,
                        change_message='Website booking form se submit hua',
                        single_object=True,
                    )
            except Exception:
                import logging
                logging.getLogger(__name__).exception('Failed to write admin LogEntry for booking')
            messages.success(request, 'आपकी बुकिंग दर्ज कर ली गई है! हम जल्द आपसे संपर्क करेंगे।')
            return redirect('booking')
    else:
        form = BookingForm()

    return render(request, 'booking.html', {'form': form})