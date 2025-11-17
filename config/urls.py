"""
URL configuration for EXPAT project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # API endpoints
    path('api/auth/', include('apps.accounts.urls')),
    path('api/candidates/', include('apps.candidates.urls')),
    path('api/recruiters/', include('apps.recruiters.urls')),
    path('api/jobs/', include('apps.jobs.urls')),
    path('api/matching/', include('apps.matching.urls')),
    path('api/payments/', include('apps.payments.urls')),
    path('api/social/', include('apps.social_watcher.urls')),
    path('api/messages/', include('apps.messaging.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
