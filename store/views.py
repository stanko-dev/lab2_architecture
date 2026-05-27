from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from .forms import BikeOrderForm, EnglishLoginForm, RegisterForm
from .models import BikeOrder
from .patterns.builder import BikeOrderDirector, ElectricBikeBuilder, RegularBikeBuilder
from .services.registration_facade import RegistrationFacade


def home_view(request):
    """MVC Controller: receives a request and renders the interface template."""

    return render(request, "store/home.html")


def register_view(request):
    """Controller delegates the mandatory registration process to the Facade."""

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        facade = RegistrationFacade()
        success, user, errors = facade.register(request, form.cleaned_data)
        if success:
            request.session["registered_email"] = user.email if user else ""
            return redirect("registration_success")
        for error in errors:
            messages.error(request, error)

    return render(request, "store/register.html", {"form": form})


def registration_success_view(request):
    return render(
        request,
        "store/registration_success.html",
        {"email": request.session.get("registered_email", "")},
    )


def activate_account_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save(update_fields=["is_active"])
        login(request, user)
        messages.success(request, "Your email is confirmed. You are now signed in.")
        return redirect("order")

    messages.error(request, "The confirmation link is invalid or expired.")
    return redirect("register")


class StoreLoginView(LoginView):
    template_name = "store/login.html"
    authentication_form = EnglishLoginForm
    redirect_authenticated_user = True


class StoreLogoutView(LogoutView):
    next_page = reverse_lazy("home")


@login_required
def order_view(request):
    """Controller uses one order form and one Director method for both bike types."""

    initial_contact = {
        "customer_name": request.user.get_full_name() or request.user.username,
        "customer_email": request.user.email,
    }
    form = BikeOrderForm(
        request.POST or None,
        user=request.user,
        initial=None if request.method == "POST" else initial_contact,
    )
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        builder = ElectricBikeBuilder() if data["bike_type"] == "electric" else RegularBikeBuilder()

        # Builder: BikeOrderDirector.create_order is the single shared creation method.
        product = BikeOrderDirector().create_order(builder, data)

        order = BikeOrder.objects.create(
            user=request.user,
            customer_name=data.get("customer_name") or request.user.get_full_name() or request.user.username,
            customer_email=data.get("customer_email") or request.user.email,
            bike_type=product.bike_type,
            frame_size=product.frame_size,
            color=product.color,
            brake_type=product.brake_type,
            wheel_size=product.wheel_size,
            battery_capacity=product.battery_capacity,
            motor_power=product.motor_power,
            range_km=product.range_km,
            final_price=product.final_price,
        )
        return redirect("order_success", pk=order.pk)

    return render(request, "store/order.html", {"form": form})


@login_required
def order_success_view(request, pk):
    order = get_object_or_404(BikeOrder, pk=pk, user=request.user)
    return render(request, "store/order_success.html", {"order": order})


@login_required
def orders_list_view(request):
    orders = BikeOrder.objects.filter(user=request.user).select_related("user").order_by("-created_at")
    return render(request, "store/orders_list.html", {"orders": orders})
