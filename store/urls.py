from django.urls import path

from . import views


urlpatterns = [
    path("", views.home_view, name="home"),
    path("register/", views.register_view, name="register"),
    path("registered/", views.registration_success_view, name="registration_success"),
    path("activate/<uidb64>/<token>/", views.activate_account_view, name="activate_account"),
    path("login/", views.StoreLoginView.as_view(), name="login"),
    path("logout/", views.StoreLogoutView.as_view(), name="logout"),
    path("order/", views.order_view, name="order"),
    path("order/<int:pk>/success/", views.order_success_view, name="order_success"),
    path("orders/", views.orders_list_view, name="orders_list"),
]
