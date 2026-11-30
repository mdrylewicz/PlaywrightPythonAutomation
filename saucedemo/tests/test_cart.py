import re

import allure
import pytest
from playwright.sync_api import Page, expect

from saucedemo.methods.cart_methods import CartMethods
from saucedemo.methods.header_methods import HeaderMethods
from saucedemo.methods.inventory_methods import InventoryMethods
from saucedemo.methods.login_methods import LoginMethods
from saucedemo.methods.testdata import Products
from saucedemo.page.checkout_page import CheckoutPage
from saucedemo.page.inventory_page import InventoryPage


@allure.feature("Cart")
class TestCart:
    @pytest.fixture(autouse=True)
    def _two_products_in_cart(self, login: LoginMethods, inventory: InventoryMethods, header: HeaderMethods) -> None:
        login.login_as()
        inventory.add_to_cart(Products.BACKPACK, Products.FLEECE_JACKET)
        header.open_cart()

    def test_shows_the_products_that_were_added(self, cart: CartMethods, header: HeaderMethods) -> None:
        expect(header.locators.title).to_have_text("Your Cart")
        assert cart.get_item_names() == [Products.BACKPACK, Products.FLEECE_JACKET]

    def test_removing_a_product_takes_it_out_of_the_cart(self, cart: CartMethods, header: HeaderMethods) -> None:
        cart.remove(Products.BACKPACK)
        assert cart.get_item_names() == [Products.FLEECE_JACKET]
        expect(header.locators.cart_badge).to_have_text("1")

    def test_cart_is_kept_after_continuing_shopping(self, cart: CartMethods, header: HeaderMethods, page: Page) -> None:
        cart.continue_shopping()
        expect(page).to_have_url(re.compile(re.escape(InventoryPage.path) + "$"))
        expect(header.locators.cart_badge).to_have_text("2")

    def test_checkout_button_goes_to_the_information_step(self, cart: CartMethods, page: Page) -> None:
        cart.checkout()
        expect(page).to_have_url(re.compile(re.escape(CheckoutPage.info_path) + "$"))
