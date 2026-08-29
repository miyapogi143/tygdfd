from django.contrib import admin
from .models import Category, Product, StockTransaction

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "sku", "category", "quantity", "reorder_level", "unit_price", "status")
    list_filter = ("category", "status")
    search_fields = ("name", "sku", "supplier")

@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ("product", "transaction_type", "quantity", "performed_by", "created_at")
    list_filter = ("transaction_type",)
    search_fields = ("product__name", "product__sku")
