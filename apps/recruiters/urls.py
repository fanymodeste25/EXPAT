from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RecruiterViewSet, RecruiterReviewViewSet

router = DefaultRouter()
router.register(r'profiles', RecruiterViewSet, basename='recruiter')
router.register(r'reviews', RecruiterReviewViewSet, basename='review')

urlpatterns = [
    path('', include(router.urls)),
]
