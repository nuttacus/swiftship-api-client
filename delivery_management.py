"""Delivery management demonstrations for SwiftShip Logistics."""

import traceback
from abc import ABC, abstractmethod


# 1.2.3 Custom Exceptions
class DeliveryExceptions(Exception):
    """Custom exception for invalid delivery dates"""

    pass
    # pass to indicate that this is a placeholder for the actual implementation


class BaseDelivery(ABC):
    """Abstract base class enforcing a calculate_cost() contract"""

    @abstractmethod
    def calculate_cost(self) -> float:  # -> used since self is a supertype
        """Every delivery type MUST implement cost calculations"""
        pass  # pass as a placehodler for implementation in subclasses


# 1.1.1 Delivery class (encapsulation)


class Delivery(BaseDelivery):
    """Delivery class encapsulating delivery details and cost calculation"""

    COST_PER_KG = 5.0  # Cost per kilogram for delivery

    def __init__(
        self,
        tracking_id: str,
        destination: str,
        weight: float,
        cost: float = 0.0,
    ):
        # public attributes for tracking_id and destinations
        self.tracking_id = tracking_id
        self.destination = destination

        # private attributes for weight and cost to enforce encapsulation
        self.__weight = weight = 0.0
        self.__cost = 0.0
        self.set_weight(weight)  # Use setter to validate weight

    def get_weight(self) -> float:
        """Getter for weight"""
        return self.__weight

    def set_weight(self, value: float):
        """Validates and sets __weight.

        Raises DeliveryExceptions for invalid weight.
        """
        try:
            value = float(value)  # catches non-numeric values
        except (ValueError, TypeError) as e:
            raise DeliveryExceptions("Weight must be a numeric value.") from e

        if value < 0:
            raise DeliveryExceptions("Weight cannot be negative.")

        self.__weight = value
        self.__cost = self.calculate_cost()
        # Update cost whenever weight is set

    def get_cost(self) -> float:
        """returns the calculated cost of delivery"""
        return self.__cost

    # abstract method implementation
    def calculate_cost(self) -> float:
        """Calculates cost based on weight and a fixed rate"""
        return self.__weight * self.COST_PER_KG

    # Static method for validating delivery dates
    @staticmethod
    def validate_delivery_date(weight: bool):
        """returns True if the delivery date is valid, False otherwise"""
        try:
            return float(weight) >= 0  # Valid if weight is non-negative
        except (ValueError, TypeError):
            return False  # Invalid if weight is non-numeric or None

    # Class Method
    @classmethod
    def from_string(cls, delivery_str: str):
        """Creates a delivery object from a string in the format
        'tracking_id,destination,weight'.
        """
        try:
            parts = delivery_str.split(",")
            if len(parts) != 3:
                raise DeliveryExceptions(
                    "Input string must be in the format "
                    "'tracking_id,destination,weight'."
                )
            tracking_id, destination, weight = (
                p.strip() for p in parts
            )  # strip to remove any leading/trailing whitespace
            return cls(
                tracking_id, destination, float(weight)
            )  # Convert weight to float
        except ValueError as e:
            raise DeliveryExceptions("Invalid delivery data") from e

    def __str__(self) -> str:
        return (
            f"[Delivery] ID: {self.tracking_id} | "
            f"Dest: {self.destination} | "
            f"Weight: {self.__weight:.2f} kg | "
            f"Cost: R{self.__cost:.2f}"
        )


# 1. 1.2 Subclasses (Inheritance and Polymorphism)
class StandardDelivery(Delivery):
    """Standard delivery with no additional cost"""

    COST_PER_KG = 5.0  # Inherits cost per kg from Delivery

    def __init__(self, tracking_id: str, destination: str, weight: float):
        """Initialize a standard delivery.

        Includes the given tracking ID, destination, and weight.
        """
        super().__init__(
            tracking_id, destination, weight
        )  # Call the parent constructor

    def calculate_cost(self) -> float:
        """Calculates the cost for standard delivery."""
        return super().calculate_cost()

    # class method
    @classmethod
    def from_string(cls, delivery_str: str) -> "StandardDelivery":
        """pulls data from string"""
        parts = delivery_str.split(",")
        if len(parts) != 3:
            raise DeliveryExceptions(
                "Invalid delivery data"
            ) from ValueError(
                "Input string must be in the format "
                "'tracking_id,destination,weight'."
            )
        tracking_id, destination, weight = (
            p.strip() for p in parts
        )  # strip to remove any leading/trailing whitespace
        try:
            weight = float(weight)  # Convert weight to float
        except ValueError as e:
            raise DeliveryExceptions("Weight must be a numeric value.") from e
        return cls(tracking_id, destination, weight)

    def __str__(self) -> str:
        return (
            f"[Standard Delivery] ID: {self.tracking_id} | "
            f"Dest: {self.destination} | "
            f"Weight: {self.get_weight():.2f} kg | "
            f"Cost: R{self.get_cost():.2f}"
        )


class ExpressDelivery(Delivery):
    """calculations for express delivery with an additional fixed fee"""

    COST_PER_KG = 5.0  # Base cost per kg
    EXPRESS_FEE = 20.0  # Additional fee for express delivery

    def __init__(self, tracking_id: str, destination: str, weight: float):
        super().__init__(tracking_id, destination, weight)

    def calculate_cost(self) -> float:
        """Express =  R5.00 base cost * express fee"""
        return self.get_weight() * self.COST_PER_KG + self.EXPRESS_FEE

    # class method
    @classmethod
    def from_string(cls, delivery_str: str) -> "ExpressDelivery":
        """pulls data from string"""
        try:
            parts = delivery_str.split(",")
            if len(parts) != 3:
                raise ValueError(
                    "Expected 3 comma-separated values: tracking_id, "
                    "destination, weight."
                )
            tracking_id, destination, weight = (
                p.strip() for p in parts
            )  # strip to remove any leading/trailing whitespace
            return cls(
                tracking_id, destination, float(weight)
            )  # Convert weight to float
        except ValueError as e:
            raise DeliveryExceptions("Invalid delivery data") from e

    def __str__(self) -> str:
        return (
            f"[Express Delivery] ID: {self.tracking_id} | "
            f"Dest: {self.destination} | "
            f"Weight: {self.get_weight():.2f} kg | "
            f"Cost: R{self.get_cost():.2f}"
        )


# 1.2.2 Exception handling in action
def handle_delivery_error(e: DeliveryExceptions):
    """Print the delivery error message and stack trace."""
    print(f"Delivery error: {e}\n")
    print("Traceback details:\n")
    traceback.print_exc()  # traceback method used


# Main demo
def main():
    print("=== SwiftShip Logistics Delivery Management Demo ===")

    # 1. Validate deliveries
    print("\n >>> 1. Creating Valid Deliveries:\n")

    standard = StandardDelivery("SS-001", "Cape Town", 10.0)
    express = ExpressDelivery("SS-002", "Johannesburg", 5.0)

    deliveries = [standard, express]
    for d in deliveries:
        print(d)  # __str__ demos
        # 2. Polymorphism
    print("\n >>> 2. Polymorphism: calculate_cost on each type.\n")
    for d in deliveries:
        print(f"Cost for {d}: R{d.calculate_cost():.2f}")

    # 3. Encapsulation Verifications
    print("\n >>> 3. Encapsulation: Getters and Setters:\n")
    print(
        f"Original weight for {standard.tracking_id}: "
        f"{standard.get_weight()} kg"
    )
    standard.set_weight(15.0)  # Update weight using setter
    print(
        f"Updated weight for {standard.tracking_id}: "
        f"{standard.get_weight()} kg"
    )
    print(
        f"Updated cost for {standard.tracking_id}: "
        f"R{standard.get_cost():.2f}"
    )

    # 4. Static Method Validation
    print("\n >>> 4. Static Method: Validate Delivery Dates:\n")
    for val in [5.0, -3.0, "abc", 0]:
        is_valid = Delivery.validate_delivery_date(val)
        print(f"Is '{val}' a valid delivery weight? {is_valid}")

    # 5. Class Method from_string
    print("\n >>> 5. Class Method: Create from String:\n")
    obj = ExpressDelivery.from_string("SS-003, Durban, 8.0")
    print(obj)

    # 6. Exception (negative weight)
    print("\n >>> 6. Exception Handling: Negative Weight:\n")
    try:
        StandardDelivery("SS-004", "Pretoria", -5.0)
    except DeliveryExceptions as e:
        handle_delivery_error(e)

    # 7. Exception (non-numeric weight)
    print("\n >>> 7. Exception Handling: Non-numeric Weight:\n")
    try:
        ExpressDelivery("SS-005", "Port Elizabeth", "heavy")
    except DeliveryExceptions as e:
        handle_delivery_error(e)

    print("\n>>> 8. Exception: malformed from_string input\n")
    try:
        Delivery.from_string("only-two-fields,oops")
    except DeliveryExceptions as e:
        handle_delivery_error(e)


if __name__ == "__main__":
    main()
