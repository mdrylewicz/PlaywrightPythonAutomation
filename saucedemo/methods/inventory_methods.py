from typing import Literal

from playwright.sync_api import Page

from saucedemo.methods.testdata import parse_price
from saucedemo.page.inventory_page import InventoryPage
from utility.step import step

SortOption = Literal["az", "za", "lohi", "hilo"]


class InventoryMethods:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.locators = InventoryPage(page)

    @step("Open inventory page")
    def open(self) -> None:
        self.page.goto(InventoryPage.path)

    @step("Add to cart: {names}")
    def add_to_cart(self, *names: str) -> None:
        for name in names:
            self.locators.add_to_cart_button(name).click()

    @step("Remove from cart: {names}")
    def remove_from_cart(self, *names: str) -> None:
        for name in names:
            self.locators.remove_button(name).click()

    @step("Sort products by {option}")
    def sort_by(self, option: SortOption) -> None:
        self.locators.sort_dropdown.select_option(option)

    @step("Read product names")
    def get_product_names(self) -> list[str]:
        return self.locators.item_names.all_text_contents()

    @step("Read product prices")
    def get_product_prices(self) -> list[float]:
        return [parse_price(text) for text in self.locators.item_prices.all_text_contents()]

    @step("Read price of {name}")
    def get_price(self, name: str) -> float:
        return parse_price(self.locators.item(name).get_by_test_id("inventory-item-price").text_content() or "")
