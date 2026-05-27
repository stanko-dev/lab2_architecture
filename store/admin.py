from django.contrib import admin

from .models import BikeOrder


@admin.register(BikeOrder)
class BikeOrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "bike_type",
        "user",
        "customer_email",
        "final_price",
        "created_at",
    )
    list_filter = ("bike_type", "user", "brake_type", "frame_size", "created_at")
    search_fields = ("customer_name", "customer_email", "user__username", "user__email")
    readonly_fields = ("created_at",)
