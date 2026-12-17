"""
URL patterns for neighborhoods app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NeighborhoodViewSet, SchoolViewSet, PointOfInterestViewSet

router = DefaultRouter()
router.register(r'schools', SchoolViewSet, basename='school')
router.register(r'poi', PointOfInterestViewSet, basename='poi')
# Last, because its detail route matches any word
router.register(r'', NeighborhoodViewSet, basename='neighborhood')

urlpatterns = [
    path('', include(router.urls)),
]
