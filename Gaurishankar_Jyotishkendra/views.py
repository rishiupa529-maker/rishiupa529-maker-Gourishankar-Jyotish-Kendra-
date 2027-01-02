from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.models import LogEntry, ADDITION
from django.contrib.auth import get_user_model
from booking.forms import BookingForm
from booking.models import Booking

from blog.models import Blog, Category


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def service(request):
    return render(request, 'service.html')


def gallery(request):
    return render(request, 'gallery.html')


def contact(request):
    return render(request, 'contact.html')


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
