from django.contrib import admin
from .models import Portfolio, Asset


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'created_at')
    search_fields = ('user__username', 'name')
    list_filter = ('created_at',)


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('id', 'portfolio', 'symbol', 'coingecko_id', 'quantity')
    search_fields = ('symbol', 'coingecko_id', 'portfolio__user__username')
    list_filter = ('symbol',)
