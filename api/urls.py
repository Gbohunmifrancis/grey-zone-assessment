from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import (
    UserRegistrationView,
    PortfolioDetailView,
    AssetCreateView,
    AssetDetailView,
)

urlpatterns = [
    # User Authentication
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('token/', TokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # Portfolio Management
    path('portfolio/', PortfolioDetailView.as_view(), name='portfolio-detail'),
    
    # Asset Management
    path('portfolio/assets/', AssetCreateView.as_view(), name='asset-list-create'),
    path('portfolio/assets/<int:pk>/', AssetDetailView.as_view(), name='asset-detail'),
]
