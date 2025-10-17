from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import Portfolio, Asset


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration with password strength validation
    """
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        style={'input_type': 'password'},
        min_length=8,
        help_text="Password must be at least 8 characters long"
    )
    password_confirm = serializers.CharField(
        write_only=True, 
        required=True, 
        style={'input_type': 'password'},
        help_text="Re-enter your password for confirmation"
    )

    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'password_confirm', 'email')
        extra_kwargs = {
            'email': {'required': True},
            'username': {'min_length': 3}
        }

    def validate_email(self, value):
        """
        Check that the email is not already registered
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_username(self, value):
        """
        Check that the username is not already taken
        """
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate_password(self, value):
        """
        Validate password strength using Django's password validators
        """
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        return value

    def validate(self, attrs):
        """
        Check that the two password fields match
        """
        if attrs.get('password') != attrs.get('password_confirm'):
            raise serializers.ValidationError({
                "password_confirm": "Password fields didn't match."
            })
        return attrs

    def create(self, validated_data):
        """
        Create a new user with encrypted password (using PBKDF2 algorithm by default)
        """
        # Remove password_confirm from validated_data
        validated_data.pop('password_confirm', None)
        
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', '')
        )
        return user


class AssetSerializer(serializers.ModelSerializer):
    """
    Serializer for Asset model with enhanced validation
    """
    portfolio = serializers.PrimaryKeyRelatedField(read_only=True)
    coingecko_id = serializers.CharField(
        max_length=100,
        help_text="CoinGecko ID (e.g., 'bitcoin', 'ethereum')"
    )
    symbol = serializers.CharField(
        max_length=10,
        help_text="Crypto symbol (e.g., 'BTC', 'ETH')"
    )

    class Meta:
        model = Asset
        fields = ('id', 'portfolio', 'coingecko_id', 'symbol', 'quantity')

    def validate_coingecko_id(self, value):
        """
        Ensure coingecko_id is lowercase and valid format
        """
        if not value:
            raise serializers.ValidationError("CoinGecko ID is required.")
        
        # Convert to lowercase for consistency
        value = value.lower().strip()
        
        # Basic validation - only alphanumeric and hyphens
        if not all(c.isalnum() or c == '-' for c in value):
            raise serializers.ValidationError(
                "CoinGecko ID can only contain letters, numbers, and hyphens."
            )
        
        return value

    def validate_symbol(self, value):
        """
        Ensure symbol is uppercase and valid format
        """
        if not value:
            raise serializers.ValidationError("Symbol is required.")
        
        # Convert to uppercase for consistency
        value = value.upper().strip()
        
        # Symbol should only contain letters
        if not value.isalpha():
            raise serializers.ValidationError(
                "Symbol should only contain letters."
            )
        
        return value

    def validate_quantity(self, value):
        """
        Ensure quantity is positive and within reasonable limits
        """
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        
        # Add maximum limit to prevent overflow
        if value > 999999999:
            raise serializers.ValidationError(
                "Quantity is too large. Maximum allowed is 999,999,999."
            )
        
        return value

    def validate(self, attrs):
        """
        Cross-field validation
        """
        # Check for duplicate assets in the same portfolio
        if self.instance is None:  # Only for creation
            portfolio = self.context.get('request').user.portfolio
            coingecko_id = attrs.get('coingecko_id')
            
            if Asset.objects.filter(portfolio=portfolio, coingecko_id=coingecko_id).exists():
                raise serializers.ValidationError({
                    "coingecko_id": f"You already have {coingecko_id} in your portfolio. Please update the existing asset instead."
                })
        
        return attrs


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
