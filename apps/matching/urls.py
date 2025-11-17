from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JobMatchViewSet, MatchingWeightViewSet

router = DefaultRouter()
router.register(r'matches', JobMatchViewSet, basename='match')
router.register(r'weights', MatchingWeightViewSet, basename='weight')

urlpatterns = [
    path('', include(router.urls)),
]
