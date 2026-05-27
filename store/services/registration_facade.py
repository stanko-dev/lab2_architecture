from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


class ClientRegistrationValidator:
    """Facade subsystem: validates client data before it reaches the database."""

    def validate(self, form_data: dict) -> list[str]:
        errors: list[str] = []
        username = (form_data.get("username") or "").strip()
        email = (form_data.get("email") or "").strip().lower()
        password = form_data.get("password1") or ""
        password_confirmation = form_data.get("password2") or ""
        full_name = (form_data.get("full_name") or "").strip()

        if not username:
            errors.append("Username is required.")
        elif User.objects.filter(username__iexact=username).exists():
            errors.append("This username is already used.")

        if not full_name:
            errors.append("Full name is required.")

        if not email:
            errors.append("Email is required.")
        elif "@" not in email or "." not in email.split("@")[-1]:
            errors.append("Enter a valid email address.")
        elif User.objects.filter(email__iexact=email).exists():
            errors.append("This email is already registered.")

        if not password:
            errors.append("Password is required.")
        elif len(password) < 8:
            errors.append("Password must contain at least 8 characters.")

        if password != password_confirmation:
            errors.append("Password confirmation does not match.")

        return errors


class ClientRepository:
    """Facade subsystem: stores a client in SQLite through Django ORM."""

    def create_client(self, form_data: dict) -> User:
        full_name = form_data["full_name"].strip()
        name_parts = full_name.split(maxsplit=1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        return User.objects.create_user(
            username=form_data["username"].strip(),
            email=form_data["email"].strip().lower(),
            password=form_data["password1"],
            first_name=first_name,
            last_name=last_name,
            is_active=False,
        )


class EmailConfirmationService:
    """Facade subsystem: sends the registration confirmation email."""

    def send_confirmation(self, request, user: User) -> None:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_url = request.build_absolute_uri(
            reverse("activate_account", kwargs={"uidb64": uid, "token": token})
        )
        send_mail(
            subject="Confirm your Bike Shop registration",
            message=(
                f"Hello, {user.first_name or user.username}!\n\n"
                "Your Bike Shop account was created. Confirm it using this link:\n"
                f"{activation_url}\n\n"
                "This message is printed by Django console email backend in development."
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )


class RegistrationFacade:
    """Facade: hides validation, database persistence, and email confirmation."""

    def __init__(self) -> None:
        self.validator = ClientRegistrationValidator()
        self.repository = ClientRepository()
        self.email_service = EmailConfirmationService()

    def register(self, request, form_data: dict) -> tuple[bool, User | None, list[str]]:
        # The controller calls only this method; the internal registration steps stay here.
        errors = self.validator.validate(form_data)
        if errors:
            return False, None, errors

        user = self.repository.create_client(form_data)
        self.email_service.send_confirmation(request, user)
        return True, user, []
