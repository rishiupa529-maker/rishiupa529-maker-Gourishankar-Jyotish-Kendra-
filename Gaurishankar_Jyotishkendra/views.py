from urllib.parse import quote

from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from booking.forms import BookingForm

from blog.models import Blog, Category

WHATSAPP_NUMBER = '919981866396'


def _whatsapp_url(text):
    return f'https://wa.me/{WHATSAPP_NUMBER}?text={quote(text)}'


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def service(request):
    return render(request, 'service.html')


def gallery(request):
    return render(request, 'gallery.html')


def contact(request):
    whatsapp_url = None
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        text = (
            'नया संपर्क फ़ॉर्म Submission:\n\n'
            f'नाम: {name}\n'
            f'मोबाइल: {mobile}\n'
            f'ईमेल: {email or "-"}\n'
            f'विषय: {subject or "-"}\n'
            f'संदेश: {message}'
        )
        whatsapp_url = _whatsapp_url(text)
        messages.success(request, 'धन्यवाद! अब WhatsApp पर भेजें बटन दबाकर details share करें।')
    return render(request, 'contact.html', {'whatsapp_url': whatsapp_url})


def blog_list(request):
    """Show all published blogs"""
    blogs = Blog.objects.filter(status='published').select_related('author', 'category')
    featured_blogs = blogs.filter(is_featured=True)[:3]
    context = {
        'blogs': blogs,
        'categories': Category.objects.all(),
        'featured_blogs': featured_blogs,
    }
    return render(request, 'blog_list.html', context)


def blog_detail(request, slug):
    """Show single published blog"""
    blog = get_object_or_404(Blog, slug=slug, status='published')
    Blog.objects.filter(pk=blog.pk).update(views=blog.views + 1)
    related_blogs = (
        Blog.objects.filter(status='published')
        .exclude(pk=blog.pk)
        .select_related('author', 'category')[:3]
    )
    context = {
        'blog': blog,
        'related_blogs': related_blogs,
    }
    return render(request, 'blog_detail.html', context)


def category_blogs(request, slug):
    """Show published blogs of a category"""
    category = get_object_or_404(Category, slug=slug)
    blogs = (
        Blog.objects.filter(status='published', category=category)
        .select_related('author', 'category')
    )
    context = {
        'category': category,
        'blogs': blogs,
        'categories': Category.objects.all(),
    }
    return render(request, 'category_blogs.html', context)


def featured_blogs(request):
    """Show only featured published blogs"""
    blogs = (
        Blog.objects.filter(status='published', is_featured=True)
        .select_related('author', 'category')
    )
    context = {
        'blogs': blogs,
        'categories': Category.objects.all(),
        'featured_blogs': blogs[:3],
    }
    return render(request, 'blog_list.html', context)


def panchang_view(request):
    """Daily Panchang - Tithi, Nakshatra, Yoga, Rahukaal"""
    from datetime import datetime

    error = None
    result = None
    try:
        from .panchang_calc import CITIES, compute_panchang
    except Exception:
        CITIES, compute_panchang = {}, None
        error = 'पंचांग सेवा अस्थायी रूप से उपलब्ध नहीं है'

    city_key = request.GET.get('city', 'ujjain')
    if city_key not in CITIES:
        city_key = next(iter(CITIES), 'ujjain')

    date_str = request.GET.get('date', '')
    for_date = None
    if date_str:
        try:
            for_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            date_str = ''

    if compute_panchang:
        try:
            result = compute_panchang(city_key, for_date)
        except Exception as e:
            import logging
            logging.getLogger(__name__).exception('Panchang calculation failed')
            error = f'पंचांग गणना में त्रुटि: {e}'

    return render(request, 'panchang.html', {
        'result': result,
        'error': error,
        'cities': CITIES,
        'selected_city': city_key,
        'selected_date': date_str,
        'today': datetime.now().date().isoformat(),
    })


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
