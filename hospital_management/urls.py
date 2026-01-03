from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import home

urlpatterns = [
    path('', home, name='home'),
    path('', include('core.urls')),
    # Django admin placed after app routes so app-level '/admin/...' can override if needed
    path('admin/', admin.site.urls),
    path('patients/', include('patients.urls')),
    path('doctors/', include('doctors.urls')),
    path('appointments/', include('appointments.urls')),
    path('inventory/', include('inventory.urls')),
    path('billing/', include('billing.urls')),
    path('staff/', include('staff.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site header
admin.site.site_header = "Sehat Clinic Administration"
admin.site.site_title = "Sehat Clinic Admin Portal"
admin.site.index_title = "Welcome to Sehat Clinic Admin Portal"