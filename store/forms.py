from django import forms
from django.contrib.auth.forms import AuthenticationForm


class EnglishLoginForm(AuthenticationForm):
    username = forms.CharField(label="Username")
    password = forms.CharField(label="Password", widget=forms.PasswordInput)


class RegisterForm(forms.Form):
    full_name = forms.CharField(label="Full name", max_length=120)
    username = forms.CharField(label="Username", max_length=150)
    email = forms.EmailField(label="Email")
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password1") != cleaned.get("password2"):
            self.add_error("password2", "Passwords must match.")
        return cleaned


class BikeOrderForm(forms.Form):
    BIKE_TYPES = [
        ("regular", "Regular Bike"),
        ("electric", "Electric Bike"),
    ]
    FRAME_SIZES = [("S", "S"), ("M", "M"), ("L", "L"), ("XL", "XL")]
    COLORS = [
        ("graphite", "Graphite"),
        ("white", "White"),
        ("green", "Forest Green"),
        ("red", "Signal Red"),
    ]
    BRAKES = [
        ("rim", "Rim brakes"),
        ("mechanical_disc", "Mechanical disc"),
        ("hydraulic_disc", "Hydraulic disc"),
    ]
    WHEELS = [("26", "26 inch"), ("27.5", "27.5 inch"), ("29", "29 inch")]
    BATTERIES = [("360 Wh", "360 Wh"), ("500 Wh", "500 Wh"), ("720 Wh", "720 Wh")]
    MOTORS = [("250 W", "250 W"), ("350 W", "350 W"), ("500 W", "500 W")]

    customer_name = forms.CharField(label="Customer name", max_length=120, required=False)
    customer_email = forms.EmailField(label="Customer email", required=False)
    bike_type = forms.ChoiceField(label="Bike type", choices=BIKE_TYPES)
    frame_size = forms.ChoiceField(label="Frame size", choices=FRAME_SIZES)
    color = forms.ChoiceField(label="Color", choices=COLORS)
    brake_type = forms.ChoiceField(label="Brake type", choices=BRAKES)
    wheel_size = forms.ChoiceField(label="Wheel size", choices=WHEELS)
    battery_capacity = forms.ChoiceField(
        label="Battery capacity",
        choices=[("", "Not used for regular bikes")] + BATTERIES,
        required=False,
    )
    motor_power = forms.ChoiceField(
        label="Motor power",
        choices=[("", "Not used for regular bikes")] + MOTORS,
        required=False,
    )
    range_km = forms.IntegerField(
        label="Range, km",
        min_value=20,
        max_value=180,
        required=False,
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        bike_type = cleaned.get("bike_type")

        if not getattr(self.user, "is_authenticated", False):
            if not cleaned.get("customer_name"):
                self.add_error("customer_name", "Name is required for guest orders.")
            if not cleaned.get("customer_email"):
                self.add_error("customer_email", "Email is required for guest orders.")

        if bike_type == "electric":
            if not cleaned.get("battery_capacity"):
                self.add_error("battery_capacity", "Battery is required for electric bikes.")
            if not cleaned.get("motor_power"):
                self.add_error("motor_power", "Motor power is required for electric bikes.")
            if cleaned.get("range_km") is None:
                self.add_error("range_km", "Range is required for electric bikes.")
        else:
            cleaned["battery_capacity"] = ""
            cleaned["motor_power"] = ""
            cleaned["range_km"] = None

        return cleaned
