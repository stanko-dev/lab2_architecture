from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Product:
    """Builder Product: base object for both a regular bike and an electric bike."""

    bike_type: str = ""
    frame_size: str = ""
    color: str = ""
    brake_type: str = ""
    wheel_size: str = ""
    battery_capacity: str = ""
    motor_power: str = ""
    range_km: int | None = None
    final_price: Decimal = Decimal("0.00")


class Builder(ABC):
    """Builder role from the lab scheme."""

    def __init__(self) -> None:
        self.product = Product()

    def reset(self) -> None:
        self.product = Product()

    @abstractmethod
    def choose_bike_type(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def add_frame(self, frame_size: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def add_color(self, color: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def add_brakes(self, brake_type: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def add_wheels(self, wheel_size: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def add_electric_equipment(self, order_data: dict) -> None:
        raise NotImplementedError

    @abstractmethod
    def calculate_price(self) -> None:
        raise NotImplementedError

    def get_product(self) -> Product:
        return self.product


class RegularBikeBuilder(Builder):
    """ConcreteBuilder for a regular bike."""

    def choose_bike_type(self) -> None:
        self.product.bike_type = "regular"

    def add_frame(self, frame_size: str) -> None:
        self.product.frame_size = frame_size

    def add_color(self, color: str) -> None:
        self.product.color = color

    def add_brakes(self, brake_type: str) -> None:
        self.product.brake_type = brake_type

    def add_wheels(self, wheel_size: str) -> None:
        self.product.wheel_size = wheel_size

    def add_electric_equipment(self, order_data: dict) -> None:
        # Regular bikes deliberately ignore electric-only fields.
        self.product.battery_capacity = ""
        self.product.motor_power = ""
        self.product.range_km = None

    def calculate_price(self) -> None:
        frame_prices = {"S": 6200, "M": 6900, "L": 7400, "XL": 7900}
        brake_prices = {"rim": 800, "mechanical_disc": 1500, "hydraulic_disc": 2600}
        wheel_prices = {"26": 1200, "27.5": 1600, "29": 2100}
        color_prices = {"graphite": 0, "white": 350, "green": 500, "red": 650}

        total = (
            Decimal(frame_prices.get(self.product.frame_size, 6900))
            + Decimal(brake_prices.get(self.product.brake_type, 1500))
            + Decimal(wheel_prices.get(self.product.wheel_size, 1600))
            + Decimal(color_prices.get(self.product.color, 0))
        )
        self.product.final_price = total.quantize(Decimal("0.01"))


class ElectricBikeBuilder(Builder):
    """ConcreteBuilder for an electric bike."""

    def choose_bike_type(self) -> None:
        self.product.bike_type = "electric"

    def add_frame(self, frame_size: str) -> None:
        self.product.frame_size = frame_size

    def add_color(self, color: str) -> None:
        self.product.color = color

    def add_brakes(self, brake_type: str) -> None:
        self.product.brake_type = brake_type

    def add_wheels(self, wheel_size: str) -> None:
        self.product.wheel_size = wheel_size

    def add_electric_equipment(self, order_data: dict) -> None:
        self.product.battery_capacity = order_data.get("battery_capacity", "")
        self.product.motor_power = order_data.get("motor_power", "")
        self.product.range_km = order_data.get("range_km")

    def calculate_price(self) -> None:
        frame_prices = {"S": 9800, "M": 10600, "L": 11300, "XL": 12100}
        brake_prices = {"rim": 1100, "mechanical_disc": 2100, "hydraulic_disc": 3400}
        wheel_prices = {"26": 1800, "27.5": 2400, "29": 3100}
        color_prices = {"graphite": 0, "white": 450, "green": 700, "red": 850}
        battery_prices = {"360 Wh": 7200, "500 Wh": 10400, "720 Wh": 14800}
        motor_prices = {"250 W": 6800, "350 W": 9300, "500 W": 12600}
        range_price = Decimal(self.product.range_km or 0) * Decimal("18")

        total = (
            Decimal(frame_prices.get(self.product.frame_size, 10600))
            + Decimal(brake_prices.get(self.product.brake_type, 2100))
            + Decimal(wheel_prices.get(self.product.wheel_size, 2400))
            + Decimal(color_prices.get(self.product.color, 0))
            + Decimal(battery_prices.get(self.product.battery_capacity, 7200))
            + Decimal(motor_prices.get(self.product.motor_power, 6800))
            + range_price
        )
        self.product.final_price = total.quantize(Decimal("0.01"))


class BikeOrderDirector:
    """Director: one shared creation method for both regular and electric orders."""

    def create_order(self, builder: Builder, order_data: dict) -> Product:
        builder.reset()
        builder.choose_bike_type()
        builder.add_frame(order_data["frame_size"])
        builder.add_color(order_data["color"])
        builder.add_brakes(order_data["brake_type"])
        builder.add_wheels(order_data["wheel_size"])
        builder.add_electric_equipment(order_data)
        builder.calculate_price()
        return builder.get_product()
