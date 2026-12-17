"""
Views for search functionality.
"""

from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from django.db.models import Q
from rest_framework import generics, permissions, views
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from properties.filters import PropertyFilter
from properties.models import Property
from properties.serializers import PropertyListSerializer


class PropertiesSearchView(generics.ListAPIView):
    """
    Search homes with the same filters as the property list, plus distance:
    ?lat=40.75&lng=-73.99&radius=5 returns homes within 5 km, nearest first.
    """

    permission_classes = [permissions.AllowAny]
    serializer_class = PropertyListSerializer
    filterset_class = PropertyFilter
    queryset = Property.objects.select_related("property_type").prefetch_related(
        "images"
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        if "lat" not in params and "lng" not in params:
            return queryset

        try:
            lat, lng = float(params["lat"]), float(params["lng"])
            radius = float(params.get("radius", 10))
        except (KeyError, ValueError):
            raise ValidationError("lat and lng must both be numbers, and radius too")
        if not (-90 <= lat <= 90 and -180 <= lng <= 180 and radius > 0):
            raise ValidationError("lat, lng or radius is out of range")

        point = Point(lng, lat, srid=4326)
        return (
            queryset.filter(location__distance_lte=(point, D(km=radius)))
            .annotate(distance=Distance("location", point))
            .order_by("distance")
        )


class AutocompleteSearchView(views.APIView):
    """API endpoint for location search autocomplete."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        """Handle GET request for location autocomplete."""
        query = request.query_params.get("query", "")
        if len(query) < 3:
            return Response([])

        # Areas, such as Yaba in Lagos, and then whole cities and states
        areas = (
            Property.objects.exclude(address_line2="")
            .filter(Q(address_line2__icontains=query) | Q(city__istartswith=query) | Q(state__istartswith=query))
            .order_by("address_line2")
            .values_list("address_line2", "city")
            .distinct()
        )
        cities = (
            Property.objects.filter(Q(city__istartswith=query) | Q(state__istartswith=query))
            .order_by("city")
            .values_list("city", flat=True)
            .distinct()
        )
        names = [*cities, *(f"{area}, {city}" for area, city in areas)]
        return Response([{"display": name} for name in names[:10]])
