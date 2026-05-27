from django.conf import settings
from django.db import models


class BikeOrder(models.Model):
    """MVC Model: Django ORM entity that stores regular and electric bike orders."""

    REGULAR = "regular"
    ELECTRIC = "electric"

    BIKE_TYPE_CHOICES = [
        (REGULAR, "Regular Bike"),
        (ELECTRIC, "Electric Bike"),
    ]

    BRAKE_CHOICES = [
        ("rim", "Rim brakes"),
        ("mechanical_disc", "Mechanical disc"),
        ("hydraulic_disc", "Hydraulic disc"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bike_orders",
    )
    customer_name = models.CharField(max_length=120, blank=True)
    customer_email = models.EmailField(blank=True)
    bike_type = models.CharField(max_length=20, choices=BIKE_TYPE_CHOICES)
    frame_size = models.CharField(max_length=20)
    color = models.CharField(max_length=40)
    brake_type = models.CharField(max_length=30, choices=BRAKE_CHOICES)
    wheel_size = models.CharField(max_length=20)
    battery_capacity = models.CharField(max_length=40, blank=True)
    motor_power = models.CharField(max_length=40, blank=True)
    range_km = models.PositiveIntegerField(null=True, blank=True)
    final_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_bike_type_display()} #{self.pk} - {self.final_price} UAH"
