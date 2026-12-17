"""
Admin configuration for properties app.
"""

from django.conf import settings
from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin
from django.urls import path
from django.shortcuts import render
from django.db.models import Q
from .models import (
    PropertyType,
    Feature,
    Property,
    PropertyImage,
    PropertyDocument,
    PropertyReview,
    OpenHouse,
)


@admin.register(PropertyType)
class PropertyTypeAdmin(admin.ModelAdmin):
    """Admin configuration for PropertyType model."""

    list_display = ["name", "description"]
    search_fields = ["name", "description"]


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    """Admin configuration for Feature model."""

    list_display = ["name", "category", "icon"]
    list_filter = ["category"]
    search_fields = ["name"]


class PropertyImageInline(admin.TabularInline):
    """Inline admin for property images."""

    model = PropertyImage
    extra = 1
    fields = ("image", "caption", "is_primary", "order")


class PropertyDocumentInline(admin.TabularInline):
    """Inline admin for property documents."""

    model = PropertyDocument
    extra = 1
    fields = ("title", "file", "document_type")


class PropertyReviewInline(admin.TabularInline):
    """Inline admin for property reviews."""

    model = PropertyReview
    extra = 0
    readonly_fields = ["created_at"]
    fields = ("user", "rating", "comment", "created_at")


class OpenHouseInline(admin.TabularInline):
    """Inline admin for open houses."""

    model = OpenHouse
    extra = 1
    fields = ("start_time", "end_time", "description")


@admin.register(Property)
class PropertyAdmin(GISModelAdmin):
    """Admin configuration for Property model with GIS support."""

    # GIS Configuration
    gis_widget_kwargs = {
        "attrs": {
            "map_width": 800,
            "map_height": 600,
        }
    }
    default_lon = 8.6753  # Center of Nigeria
    default_lat = 9.0820
    default_zoom = 6

    actions = ["view_on_map"]

    list_display = [
        "title",
        "city",
        "state",
        "price",
        "property_type",
        "status",
        "listing_type",
        "listed_by",
    ]
    list_filter = [
        "status",
        "listing_type",
        "property_type",
        "state",
        "has_air_conditioning",
        "has_heating",
        "pets_allowed",
        "created_at",
    ]
    search_fields = [
        "title",
        "description",
        "address_line1",
        "city",
        "state",
        "zip_code",
    ]
    readonly_fields = ["created_at", "updated_at", "views_count"]

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "title",
                    "description",
                    "property_type",
                    "listing_type",
                    "status",
                    "listed_by",
                )
            },
        ),
        (
            "Location",
            {
                "fields": (
                    "address_line1",
                    "address_line2",
                    "city",
                    "state",
                    "zip_code",
                    "latitude",
                    "longitude",
                ),
                "description": "Enter latitude and longitude for map display. Location field will be auto-synced.",
            },
        ),
        (
            "Property Details",
            {
                "fields": (
                    "price",
                    "bedrooms",
                    "bathrooms",
                    "square_feet",
                    "lot_size",
                    "year_built",
                )
            },
        ),
        (
            "Features",
            {
                "fields": (
                    "has_air_conditioning",
                    "has_heating",
                    "pets_allowed",
                    "furnished",
                    "features",
                )
            },
        ),
        (
            "Media",
            {
                "fields": ("virtual_tour_url",),
                "description": "Images are managed through the Images inline section below.",
            },
        ),
        (
            "Metadata",
            {
                "fields": (
                    "views_count",
                    "favorites_count",
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    filter_horizontal = ["features"]

    inlines = [
        PropertyImageInline,
        PropertyDocumentInline,
        PropertyReviewInline,
        OpenHouseInline,
    ]

    def get_urls(self):
        """Add custom URLs for the property admin."""
        urls = super().get_urls()
        custom_urls = [
            path(
                "map-view/",
                self.admin_site.admin_view(self.map_view),
                name="property_map_view",
            ),
        ]
        return custom_urls + urls

    def map_view(self, request, selected_ids=None):
        """Custom view that shows properties on a map."""
        # Get filter parameters
        status = request.GET.get("status", "")
        listing_type = request.GET.get("listing_type", "")
        min_price = request.GET.get("min_price", "")
        max_price = request.GET.get("max_price", "")
        min_bedrooms = request.GET.get("min_bedrooms", "")
        min_bathrooms = request.GET.get("min_bathrooms", "")
        city = request.GET.get("city", "")
        state = request.GET.get("state", "")

        # Build query filters
        filters = Q()
        if status:
            filters &= Q(status=status)
        if listing_type:
            filters &= Q(listing_type=listing_type)
        if min_price:
            filters &= Q(price__gte=min_price)
        if max_price:
            filters &= Q(price__lte=max_price)
        if min_bedrooms:
            filters &= Q(bedrooms__gte=min_bedrooms)
        if min_bathrooms:
            filters &= Q(bathrooms__gte=min_bathrooms)
        if city:
            filters &= Q(city__icontains=city)
        if state:
            filters &= Q(state__icontains=state)

        # Get properties with coordinates
        if selected_ids:
            properties = Property.objects.filter(id__in=selected_ids)
        else:
            properties = Property.objects.filter(filters)

        # Prepare data for JSON
        property_data = []
        for prop in properties:
            if prop.latitude and prop.longitude:
                property_data.append(
                    {
                        "id": prop.id,
                        "title": prop.title,
                        "address_line1": prop.address_line1,
                        "city": prop.city,
                        "state": prop.state,
                        "latitude": float(prop.latitude),
                        "longitude": float(prop.longitude),
                        "price": float(prop.price),
                        "bedrooms": prop.bedrooms,
                        "bathrooms": float(prop.bathrooms),
                        "square_feet": prop.square_feet,
                        "status": prop.status,
                        "listing_type": prop.listing_type,
                    }
                )

        context = {
            "title": "Property Map View",
            "properties": properties,
            "property_data": property_data,
            "mapbox_access_token": settings.MAPBOX_ACCESS_TOKEN,
            # Include original filter parameters to maintain state
            "filters": {
                "status": status,
                "listing_type": listing_type,
                "min_price": min_price,
                "max_price": max_price,
                "min_bedrooms": min_bedrooms,
                "min_bathrooms": min_bathrooms,
                "city": city,
                "state": state,
            },
            # Include media
            "media": self.media,
        }

        return render(request, "admin/properties/property/map_view.html", context)

    def view_on_map(self, request, queryset):
        """Admin action to view selected properties on map."""
        selected = request.POST.getlist("_selected_action")
        return self.map_view(request, selected_ids=selected)

    view_on_map.short_description = "View selected properties on map"


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    """Admin configuration for PropertyImage model."""

    list_display = ["property", "caption", "is_primary", "order"]
    list_filter = ["is_primary"]
    search_fields = ["property__title", "caption"]


@admin.register(PropertyDocument)
class PropertyDocumentAdmin(admin.ModelAdmin):
    """Admin configuration for PropertyDocument model."""

    list_display = ["property", "title", "document_type"]
    list_filter = ["document_type"]
    search_fields = ["property__title", "title", "document_type"]


@admin.register(PropertyReview)
class PropertyReviewAdmin(admin.ModelAdmin):
    """Admin configuration for PropertyReview model."""

    list_display = ["property", "user", "rating", "created_at"]
    list_filter = ["rating", "created_at"]
    search_fields = ["property__title", "user__username", "comment"]
    readonly_fields = ["created_at"]


@admin.register(OpenHouse)
class OpenHouseAdmin(admin.ModelAdmin):
    """Admin configuration for OpenHouse model."""

    list_display = ["property", "start_time", "end_time"]
    list_filter = ["start_time"]
    search_fields = ["property__title", "description"]
