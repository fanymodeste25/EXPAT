from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CandidateViewSet, ExperienceViewSet, EducationViewSet, CandidatePreferenceViewSet

router = DefaultRouter()
router.register(r'profiles', CandidateViewSet, basename='candidate')
router.register(r'experiences', ExperienceViewSet, basename='experience')
router.register(r'education', EducationViewSet, basename='education')
router.register(r'preferences', CandidatePreferenceViewSet, basename='preference')

urlpatterns = [
    path('', include(router.urls)),
]
