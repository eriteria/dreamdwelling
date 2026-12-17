"""
URL patterns for properties app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PropertyViewSet, PropertyTypeViewSet, FeatureViewSet

router = DefaultRouter()
router.register(r'types', PropertyTypeViewSet, basename='property-type')
router.register(r'features', FeatureViewSet, basename='feature')
# Last, because its detail route matches any word
router.register(r'', PropertyViewSet, basename='property')

urlpatterns = [
    path('', include(router.urls)),
]
