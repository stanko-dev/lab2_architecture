# Bike Shop

This is a Django Bike Shop website for selling regular and electric bicycles.
The public pages are written as a customer-facing shop interface. The lab
architecture notes are kept in this README and in short code comments, not in
the user-facing templates.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Development Email

The project uses Django console email backend:

```python
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

After successful registration, the confirmation email is **not delivered to a real Gmail/Proton/other mailbox**. In development/lab mode Django prints the full email message in the terminal where `python manage.py runserver` is running.

For the report, take a screenshot of that terminal output with the confirmation email and activation link. Real email delivery would require an SMTP backend and real mail credentials, but that setup is not required for this laboratory demo.

## Architecture Notes For The Report

These notes document the mandatory lab requirements without exposing them in
the customer interface.

### MVC Mapping

Django formally uses MVT, but for this laboratory it maps to MVC as follows:

| MVC role | Django file |
| --- | --- |
| Model | `store/models.py` |
| View, user interface | `store/templates/store/*.html` |
| Controller | `store/views.py` |

Short comments in these files mark the MVC components.

### Builder

File: `store/patterns/builder.py`

Required roles are implemented explicitly:

| Required role | Class |
| --- | --- |
| Product | `Product` |
| Builder | `Builder` |
| ConcreteBuilder | `RegularBikeBuilder` |
| ConcreteBuilder | `ElectricBikeBuilder` |
| Director | `BikeOrderDirector` |

The critical method is:

```python
BikeOrderDirector.create_order(builder, order_data)
```

The same method creates both regular and electric bike orders. There are no separate `create_regular_order` or `create_electric_order` methods. The difference is only the concrete builder object passed into the Director.

### Facade

File: `store/services/registration_facade.py`

Required classes:

| Required class | Responsibility |
| --- | --- |
| `RegistrationFacade` | One public registration entry point |
| `ClientRegistrationValidator` | Checks required fields, email, passwords, username/email uniqueness |
| `ClientRepository` | Saves a standard Django `User` through ORM |
| `EmailConfirmationService` | Sends confirmation email through console backend |

The controller in `store/views.py` does not perform the full registration workflow directly. It calls:

```python
RegistrationFacade.register(request, form_data)
```

The Facade hides these mandatory steps:

1. receive client data;
2. validate errors;
3. save user in SQLite database;
4. send email confirmation.

## Main URLs

- `/` - home page
- `/register/` - client registration
- `/registered/` - registration success page
- `/activate/<uid>/<token>/` - email confirmation link
- `/login/` - login
- `/order/` - shared bike order page, login required
- `/order/<id>/success/` - order success page
- `/orders/` - current user's saved orders, login required
- `/admin/` - Django admin

## Database

SQLite is used through Django ORM. The `BikeOrder` model contains:

- `user`;
- `customer_name`;
- `customer_email`;
- `bike_type`;
- `frame_size`;
- `color`;
- `brake_type`;
- `wheel_size`;
- `battery_capacity`;
- `motor_power`;
- `range_km`;
- `final_price`;
- `created_at`.

`BikeOrder` is registered in Django admin with a visible list display for type, user/email, price, and creation date.

`db.sqlite3` is a persistent SQLite database file. Data does not disappear after restarting the server. Old test orders created during development may remain in the database. This is normal for development.

Customer-facing `/orders/` shows only orders owned by the currently authenticated user. Old test orders with `user=NULL` or orders owned by other users are still visible in Django admin, because admin is the full database management interface.

If you need clean screenshots, delete old orders through Django admin or Django shell:

```bash
python manage.py shell
```

```python
from store.models import BikeOrder
BikeOrder.objects.all().delete()
exit()
```

This deletes all orders, so use it only before preparing clean report screenshots and then create one new Regular Bike order and one new Electric Bike order.
