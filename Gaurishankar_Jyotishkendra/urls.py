from django.contrib import admin
from django.urls import path, re_path
from django.views.static import serve
from Gaurishankar_Jyotishkendra import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    path('admin/', admin.site.urls),

    path('', views.home, name='home'),

    path('about/', views.about, name='about'),

    path('service/', views.service, name='service'),

    path('gallery/', views.gallery, name='gallery'),

    path('contact/', views.contact, name='contact'),
    path('blogs/', views.blog_list, name='blog_list'),

    path(
        'blog/<slug:slug>/',
        views.blog_detail,
        name='blog_detail'
    ),

    # Category
    path(
        'category/<slug:slug>/',
        views.category_blogs,
        name='category_blogs'
    ),

    # Featured
    path(
        'featured/',
        views.featured_blogs,
        name='featured_blogs'
    ),

    path('panchang/', views.panchang_view, name='panchang'),

    path('booking/', views.booking_view, name='booking'),

]

# Serve static files in development and also in production with Whitenoise
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Serve media files (blog images, uploads) in all environments.
# NOTE: On Render the filesystem is ephemeral - uploads are lost on redeploy.
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]