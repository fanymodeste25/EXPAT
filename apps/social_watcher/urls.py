from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SocialSourceViewSet, SocialPostViewSet, WatcherLogViewSet

router = DefaultRouter()
router.register(r'sources', SocialSourceViewSet, basename='source')
router.register(r'posts', SocialPostViewSet, basename='post')
router.register(r'logs', WatcherLogViewSet, basename='log')

urlpatterns = [
    path('', include(router.urls)),
]
