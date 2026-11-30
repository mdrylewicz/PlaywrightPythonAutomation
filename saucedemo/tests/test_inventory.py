import allure
import pytest
from playwright.sync_api import expect

from saucedemo.methods.header_methods import HeaderMethods
from saucedemo.methods.inventory_methods import InventoryMethods
from saucedemo.methods.login_methods import LoginMethods
from saucedemo.methods.testdata import Products


@allure.feature("Inventory")
class TestInventory:
    @pytest.fixture(autouse=True)
    def _logged_in(self, login: LoginMethods) -> None:
        login.login_as()

    def test_shows_all_six_products(self, inventory: InventoryMethods) -> None:
        expect(inventory.locators.items).to_have_count(6)

    def test_products_are_sorted_a_to_z_by_default(self, inventory: InventoryMethods) -> None:
        names = inventory.get_product_names()
        assert names == sorted(names)

    def test_sort_by_name_z_to_a(self, inventory: InventoryMethods) -> None:
        inventory.sort_by("za")
        names = inventory.get_product_names()
        assert names == sorted(names, reverse=True)

    def test_sort_by_price_low_to_high(self, inventory: InventoryMethods) -> None:
        inventory.sort_by("lohi")
        prices = inventory.get_product_prices()
        assert prices == sorted(prices)

    def test_sort_by_price_high_to_low(self, inventory: InventoryMethods) -> None:
        inventory.sort_by("hilo")
        prices = inventory.get_product_prices()
        assert prices == sorted(prices, reverse=True)

    @pytest.mark.smoke
    def test_adding_products_updates_the_cart_badge(self, inventory: InventoryMethods, header: HeaderMethods) -> None:
        expect(header.locators.cart_badge).to_be_hidden()

        inventory.add_to_cart(Products.BACKPACK)
        expect(header.locators.cart_badge).to_have_text("1")

        inventory.add_to_cart(Products.BIKE_LIGHT, Products.ONESIE)
        expect(header.locators.cart_badge).to_have_text("3")

    def test_removing_a_product_updates_the_cart_badge(
        self, inventory: InventoryMethods, header: HeaderMethods
    ) -> None:
        inventory.add_to_cart(Products.BACKPACK, Products.BIKE_LIGHT)
        inventory.remove_from_cart(Products.BACKPACK)

        expect(header.locators.cart_badge).to_have_text("1")
        expect(inventory.locators.add_to_cart_button(Products.BACKPACK)).to_be_visible()
