"""Sauce Demo fixtures. Tests receive the methods classes by name:

    def test_something(login: LoginMethods, inventory: InventoryMethods) -> None: ...

Register each new methods class here.
"""

import os
from typing import Any

import allure
import pytest
from playwright.sync_api import Page, Playwright

from saucedemo.methods.cart_methods import CartMethods
from saucedemo.methods.checkout_methods import CheckoutMethods
from saucedemo.methods.header_methods import HeaderMethods
from saucedemo.methods.inventory_methods import InventoryMethods
from saucedemo.methods.login_methods import LoginMethods

BASE_URL = os.environ.get("BASE_URL_SAUCEDEMO", "https://www.saucedemo.com")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    return {**browser_context_args, "base_url": BASE_URL}


@pytest.fixture(autouse=True)
def _app_setup(playwright: Playwright) -> None:
    allure.dynamic.epic("Sauce Demo")
    # Sauce Demo tags elements with data-test="..."; get_by_test_id() uses it.
    # The setting is global, so each app sets it before every test.
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture
def login(page: Page) -> LoginMethods:
    return LoginMethods(page)


@pytest.fixture
def header(page: Page) -> HeaderMethods:
    return HeaderMethods(page)


@pytest.fixture
def inventory(page: Page) -> InventoryMethods:
    return InventoryMethods(page)


@pytest.fixture
def cart(page: Page) -> CartMethods:
    return CartMethods(page)


@pytest.fixture
def checkout(page: Page) -> CheckoutMethods:
    return CheckoutMethods(page)
