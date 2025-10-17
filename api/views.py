from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import requests
from decimal import Decimal

from .models import Portfolio, Asset
from .serializers import UserSerializer, PortfolioSerializer, AssetSerializer


class UserRegistrationView(generics.CreateAPIView):
    """
    Create a new user account.
    
    Automatically creates a portfolio for the new user upon successful registration.
    Returns the user details and a success message.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Register a new user",
        operation_description="Create a new user account. A portfolio is automatically created for the user.",
        request_body=UserSerializer,
        responses={
            201: openapi.Response(
                description="User created successfully",
                examples={
                    "application/json": {
                        "user": {
                            "id": 1,
                            "username": "johndoe",
                            "email": "john@example.com"
                        },
                        "message": "User registered successfully. Portfolio created."
                    }
                }
            ),
            400: "Bad Request - Invalid data"
        },
        tags=['Authentication']
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Automatically create a portfolio for the new user
        Portfolio.objects.create(
            user=user,
            name=f"{user.username}'s Portfolio"
        )
        
        return Response(
            {
                'user': serializer.data,
                'message': 'User registered successfully. Portfolio created.'
            },
            status=status.HTTP_201_CREATED
        )


class PortfolioDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve or update the authenticated user's portfolio.
    
    GET: Returns portfolio details with live cryptocurrency prices from CoinGecko.
    PUT/PATCH: Update portfolio information (e.g., name).
    """
    serializer_class = PortfolioSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """
        Return the portfolio for the authenticated user
        """
        portfolio, created = Portfolio.objects.get_or_create(
            user=self.request.user,
            defaults={'name': f"{self.request.user.username}'s Portfolio"}
        )
        return portfolio

    @swagger_auto_schema(
        operation_summary="Get portfolio with live prices",
        operation_description="""
        Retrieve the authenticated user's portfolio with live cryptocurrency prices from CoinGecko API.
        Returns portfolio details, total value in USD, and detailed price information for each asset.
        """,
        responses={
            200: openapi.Response(
                description="Portfolio retrieved successfully with live prices",
                examples={
                    "application/json": {
                        "portfolio": {
                            "id": 1,
                            "user": "johndoe",
                            "name": "johndoe's Portfolio",
                            "created_at": "2025-10-17T10:30:00Z",
                            "assets": [
                                {
                                    "id": 1,
                                    "portfolio": 1,
                                    "coingecko_id": "bitcoin",
                                    "symbol": "BTC",
                                    "quantity": "0.50000000"
                                }
                            ]
                        },
                        "total_portfolio_value": 15000.0,
                        "currency": "usd",
                        "assets_with_prices": [
                            {
                                "id": 1,
                                "coingecko_id": "bitcoin",
                                "symbol": "BTC",
                                "quantity": "0.50000000",
                                "current_price_usd": 30000,
                                "total_value_usd": 15000.0
                            }
                        ],
                        "price_data": {
                            "bitcoin": {"usd": 30000}
                        }
                    }
                }
            ),
            401: "Unauthorized - Invalid or missing token"
        },
        tags=['Portfolio']
    )
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve portfolio with live cryptocurrency prices from CoinGecko
        """
        portfolio = self.get_object()
        assets = portfolio.assets.all()

        # If no assets, return portfolio without price data
        if not assets.exists():
            serializer = self.get_serializer(portfolio)
            return Response({
                'portfolio': serializer.data,
                'total_portfolio_value': 0,
                'currency': 'usd',
                'message': 'No assets in portfolio'
            })

        # Collect unique CoinGecko IDs
        coingecko_ids = ','.join(set(asset.coingecko_id for asset in assets))

        # Fetch live prices from CoinGecko API
        try:
            coingecko_url = f"https://api.coingecko.com/api/v3/simple/price?ids={coingecko_ids}&vs_currencies=usd"
            response = requests.get(coingecko_url, timeout=10)
            response.raise_for_status()
            price_data = response.json()

            # Calculate asset values and total portfolio value
            total_value = Decimal('0')
            asset_details = []

            for asset in assets:
                current_price = price_data.get(asset.coingecko_id, {}).get('usd', 0)
                asset_value = Decimal(str(current_price)) * asset.quantity
                total_value += asset_value

                asset_details.append({
                    'id': asset.id,
                    'coingecko_id': asset.coingecko_id,
                    'symbol': asset.symbol,
                    'quantity': str(asset.quantity),
                    'current_price_usd': current_price,
                    'total_value_usd': float(asset_value)
                })

            serializer = self.get_serializer(portfolio)
            
            return Response({
                'portfolio': serializer.data,
                'total_portfolio_value': float(total_value),
                'currency': 'usd',
                'assets_with_prices': asset_details,
                'price_data': price_data
            })

        except requests.exceptions.RequestException as e:
            # Handle API errors gracefully
            serializer = self.get_serializer(portfolio)
            return Response({
                'portfolio': serializer.data,
                'error': 'Unable to fetch live prices from CoinGecko',
                'details': str(e),
                'message': 'Portfolio data returned without live prices'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'error': 'An unexpected error occurred',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AssetCreateView(generics.ListCreateAPIView):
    """
    List all assets in portfolio or create a new asset.
    
    GET: Returns all cryptocurrency assets in the authenticated user's portfolio.
    POST: Add a new cryptocurrency asset to the portfolio.
    """
    serializer_class = AssetSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="List all assets",
        operation_description="Retrieve all cryptocurrency assets in the authenticated user's portfolio.",
        responses={
            200: AssetSerializer(many=True),
            401: "Unauthorized - Invalid or missing token"
        },
        tags=['Assets']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Add a new asset",
        operation_description="""
        Add a new cryptocurrency asset to your portfolio.
        Requires the CoinGecko ID (e.g., 'bitcoin', 'ethereum'), symbol (e.g., 'BTC', 'ETH'), and quantity.
        """,
        request_body=AssetSerializer,
        responses={
            201: openapi.Response(
                description="Asset created successfully",
                examples={
                    "application/json": {
                        "id": 1,
                        "portfolio": 1,
                        "coingecko_id": "bitcoin",
                        "symbol": "BTC",
                        "quantity": "0.50000000"
                    }
                }
            ),
            400: "Bad Request - Invalid data",
            401: "Unauthorized - Invalid or missing token"
        },
        tags=['Assets']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def get_queryset(self):
        """
        Return assets for the authenticated user's portfolio
        """
        portfolio, created = Portfolio.objects.get_or_create(
            user=self.request.user,
            defaults={'name': f"{self.request.user.username}'s Portfolio"}
        )
        return Asset.objects.filter(portfolio=portfolio)

    def perform_create(self, serializer):
        """
        Associate the new asset with the user's portfolio
        """
        portfolio, created = Portfolio.objects.get_or_create(
            user=self.request.user,
            defaults={'name': f"{self.request.user.username}'s Portfolio"}
        )
        serializer.save(portfolio=portfolio)


class AssetDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a specific asset.
    
    GET: Get details of a specific asset.
    PUT/PATCH: Update asset information (e.g., quantity).
    DELETE: Remove asset from portfolio.
    """
    serializer_class = AssetSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Get asset details",
        operation_description="Retrieve details of a specific cryptocurrency asset.",
        responses={
            200: AssetSerializer,
            401: "Unauthorized - Invalid or missing token",
            404: "Asset not found"
        },
        tags=['Assets']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Update asset",
        operation_description="Update details of a specific asset (e.g., quantity).",
        request_body=AssetSerializer,
        responses={
            200: AssetSerializer,
            400: "Bad Request - Invalid data",
            401: "Unauthorized - Invalid or missing token",
            404: "Asset not found"
        },
        tags=['Assets']
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Partially update asset",
        operation_description="Partially update an asset (e.g., only update quantity).",
        request_body=AssetSerializer,
        responses={
            200: AssetSerializer,
            400: "Bad Request - Invalid data",
            401: "Unauthorized - Invalid or missing token",
            404: "Asset not found"
        },
        tags=['Assets']
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Delete asset",
        operation_description="Remove a cryptocurrency asset from the portfolio.",
        responses={
            204: "Asset deleted successfully",
            401: "Unauthorized - Invalid or missing token",
            404: "Asset not found"
        },
        tags=['Assets']
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)

    def get_queryset(self):
        """
        Ensure users can only access assets in their own portfolio
        """
        portfolio, created = Portfolio.objects.get_or_create(
            user=self.request.user,
            defaults={'name': f"{self.request.user.username}'s Portfolio"}
        )
        return Asset.objects.filter(portfolio=portfolio)
