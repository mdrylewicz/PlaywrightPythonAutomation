import re

import allure
import pytest
from playwright.sync_api import Page, expect

from saucedemo.methods.cart_methods import CartMethods
from saucedemo.methods.checkout_methods import CheckoutMethods
from saucedemo.methods.header_methods import HeaderMethods
from saucedemo.methods.inventory_methods import InventoryMethods
from saucedemo.methods.login_methods import LoginMethods
from saucedemo.methods.testdata import CUSTOMER, Customer, Products
from saucedemo.page.checkout_page import CheckoutPage
from saucedemo.page.inventory_page import InventoryPage


@allure.feature("Checkout")
class TestCheckout:
    @pytest.fixture(autouse=True)
    def _at_checkout(
        self, login: LoginMethods, inventory: InventoryMethods, header: HeaderMethods, cart: CartMethods
    ) -> None:
        login.login_as()
        inventory.add_to_cart(Products.BACKPACK, Products.BIKE_LIGHT)
        header.open_cart()
        cart.checkout()

    @pytest.mark.smoke
    @allure.severity(allure.severity_level.CRITICAL)
    def test_user_can_complete_a_purchase(self, checkout: CheckoutMethods, header: HeaderMethods, page: Page) -> None:
        checkout.complete_order()

        expect(page).to_have_url(re.compile(re.escape(CheckoutPage.complete_path) + "$"))
        expect(checkout.locators.complete_header).to_have_text("Thank you for your order!")
        expect(header.locators.cart_badge).to_be_hidden()

    def test_overview_totals_add_up(self, checkout: CheckoutMethods) -> None:
        checkout.fill_information()
        checkout.continue_()

        prices = checkout.get_item_prices()
        summary = checkout.get_summary()

        assert summary.subtotal == pytest.approx(sum(prices), abs=0.005)
        assert summary.total == pytest.approx(summary.subtotal + summary.tax, abs=0.005)

    @pytest.mark.parametrize(
        ("info", "error"),
        [
            pytest.param(
                Customer(last_name=CUSTOMER.last_name, postal_code=CUSTOMER.postal_code),
                "Error: First Name is required",
                id="first name is required",
            ),
            pytest.param(
                Customer(first_name=CUSTOMER.first_name, postal_code=CUSTOMER.postal_code),
                "Error: Last Name is required",
                id="last name is required",
            ),
            pytest.param(
                Customer(first_name=CUSTOMER.first_name, last_name=CUSTOMER.last_name),
                "Error: Postal Code is required",
                id="postal code is required",
            ),
        ],
    )
    def test_required_fields(self, checkout: CheckoutMethods, info: Customer, error: str) -> None:
        checkout.fill_information(info)
        checkout.continue_()
        expect(checkout.locators.error_message).to_have_text(error)

    def test_back_home_returns_to_the_products_page(self, checkout: CheckoutMethods, page: Page) -> None:
        checkout.complete_order()
        checkout.locators.back_home_button.click()
        expect(page).to_have_url(re.compile(re.escape(InventoryPage.path) + "$"))
