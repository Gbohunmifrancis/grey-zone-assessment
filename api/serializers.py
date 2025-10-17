from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Portfolio, Asset


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email')
        extra_kwargs = {
            'email': {'required': False}
        }

    def create(self, validated_data):
        """
        Create a new user with encrypted password
        """
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', '')
        )
        return user


class AssetSerializer(serializers.ModelSerializer):
    """
    Serializer for Asset model
    """
    portfolio = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Asset
        fields = ('id', 'portfolio', 'coingecko_id', 'symbol', 'quantity')

    def validate_quantity(self, value):
        """
        Ensure quantity is positive
        """
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        return value


class PortfolioSerializer(serializers.ModelSerializer):
    """
    Serializer for Portfolio model with nested assets
    """
    assets = AssetSerializer(many=True, read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Portfolio
        fields = ('id', 'user', 'name', 'created_at', 'assets')
        read_only_fields = ('created_at',)
