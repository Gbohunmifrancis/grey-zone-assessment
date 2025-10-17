from django.db import models
from django.contrib.auth.models import User


class Portfolio(models.Model):
    """
    Portfolio model - Each user has one portfolio
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='portfolio'
    )
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Portfolio - {self.name}"

    class Meta:
        verbose_name_plural = "Portfolios"


class Asset(models.Model):
    """
    Asset model - Represents a cryptocurrency holding within a portfolio
    """
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='assets'
    )
    coingecko_id = models.CharField(
        max_length=100,
        help_text="CoinGecko ID for the cryptocurrency (e.g., 'bitcoin', 'ethereum')"
    )
    symbol = models.CharField(
        max_length=10,
        help_text="Cryptocurrency symbol (e.g., 'BTC', 'ETH')"
    )
    quantity = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        help_text="Amount of cryptocurrency owned"
    )

    def __str__(self):
        return f"{self.symbol} - {self.quantity}"

    class Meta:
        verbose_name_plural = "Assets"
        ordering = ['-id']
