"""Static test data for Sauce Demo. Accounts are the ones published on its login page."""

import re
from dataclasses import dataclass

PASSWORD = "secret_sauce"


class Users:
    STANDARD = "standard_user"
    LOCKED_OUT = "locked_out_user"
    PROBLEM = "problem_user"
    PERFORMANCE_GLITCH = "performance_glitch_user"
    ERROR = "error_user"
    VISUAL = "visual_user"


class Products:
    BACKPACK = "Sauce Labs Backpack"
    BIKE_LIGHT = "Sauce Labs Bike Light"
    BOLT_T_SHIRT = "Sauce Labs Bolt T-Shirt"
    FLEECE_JACKET = "Sauce Labs Fleece Jacket"
    ONESIE = "Sauce Labs Onesie"
    RED_T_SHIRT = "Test.allTheThings() T-Shirt (Red)"


@dataclass(frozen=True)
class Customer:
    first_name: str | None = None
    last_name: str | None = None
    postal_code: str | None = None

    def __str__(self) -> str:
        return " ".join(value for value in (self.first_name, self.last_name, self.postal_code) if value)


CUSTOMER = Customer(first_name="Test", last_name="User", postal_code="12345")


def parse_price(text: str) -> float:
    """ "$29.99" or "Total: $32.39" -> 29.99 / 32.39"""
    match = re.search(r"\$(\d+(?:\.\d+)?)", text)
    if not match:
        raise ValueError(f'No price found in "{text}"')
    return float(match.group(1))
