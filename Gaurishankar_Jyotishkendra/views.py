from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from booking.forms import BookingForm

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


def kundli_view(request):
    """Kundli Analysis - birth chart calculator"""
    result = None
    error = None
    if request.method == 'POST':
        from datetime import datetime
        from .kundli_calc import compute_kundli
        try:
            dob = datetime.strptime(request.POST.get('dob', ''), '%Y-%m-%d').date()
            tob = datetime.strptime(request.POST.get('tob', ''), '%H:%M').time()
            result = compute_kundli(
                name=request.POST.get('name', '').strip() or 'Janam Patel',
                gender=request.POST.get('gender', 'male'),
                dob=dob,
                tob=tob,
                place=request.POST.get('place', '').strip(),
            )
        except ValueError as e:
            error = str(e)
        except Exception:
            import logging
            logging.getLogger(__name__).exception('Kundli calculation failed')
            error = 'Kundli calculation failed. Please check your details and try again.'
    return render(request, 'kundli.html', {
        'result': result,
        'error': error,
        'form_data': request.POST if request.method == 'POST' else None,
    })


def booking_view(request):
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'आपकी बुकिंग दर्ज कर ली गई है! हम जल्द आपसे संपर्क करेंगे।')
            return redirect('booking')
    else:
        form = BookingForm()

    return render(request, 'booking.html', {'form': form})
