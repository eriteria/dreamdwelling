"""
User serializers for DreamDwelling.
"""

from rest_framework import serializers
from .models import User, UserAddress


class UserAddressSerializer(serializers.ModelSerializer):
    """Serializer for user addresses."""

    class Meta:
        model = UserAddress
        fields = [
            "id",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "zip_code",
            "country",
            "is_default",
        ]


class UserSerializer(serializers.ModelSerializer):
    """Serializer for users."""

    addresses = UserAddressSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "bio",
            "profile_picture",
            "email_notifications",
            "is_agent",
            "license_number",
            "brokerage",
            "addresses",
        ]
        read_only_fields = ["id", "email", "is_staff", "is_superuser"]
        ref_name = (
            "CustomUser"  # Unique name to avoid conflict with djoser's UserSerializer
        )


class AgentSerializer(serializers.ModelSerializer):
    """What anyone may see about a person: no email, phone number or addresses."""

    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "profile_picture", "bio", "is_agent", "brokerage"]
