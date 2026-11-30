from dataclasses import dataclass

from playwright.sync_api import Page

from saucedemo.methods.testdata import CUSTOMER, Customer, parse_price
from saucedemo.page.checkout_page import CheckoutPage
from utility.step import step


@dataclass(frozen=True)
class OrderSummary:
    subtotal: float
    tax: float
    total: float


class CheckoutMethods:
    def __init__(self, page: Page) -> None:
        self.locators = CheckoutPage(page)

    @step("Fill in customer information {info}")
    def fill_information(self, info: Customer = CUSTOMER) -> None:
        """Fills only the fields that are set, so tests can leave one out on purpose."""
        if info.first_name is not None:
            self.locators.first_name_input.fill(info.first_name)
        if info.last_name is not None:
            self.locators.last_name_input.fill(info.last_name)
        if info.postal_code is not None:
            self.locators.postal_code_input.fill(info.postal_code)

    @step("Continue to overview")
    def continue_(self) -> None:
        self.locators.continue_button.click()

    @step("Finish order")
    def finish(self) -> None:
        self.locators.finish_button.click()

    @step("Complete order")
    def complete_order(self, info: Customer = CUSTOMER) -> None:
        """Step one + step two: enter customer info and place the order."""
        self.fill_information(info)
        self.continue_()
        self.finish()

    @step("Read item prices")
    def get_item_prices(self) -> list[float]:
        return [parse_price(text) for text in self.locators.item_prices.all_text_contents()]

    @step("Read order totals")
    def get_summary(self) -> OrderSummary:
        return OrderSummary(
            subtotal=parse_price(self.locators.subtotal_label.text_content() or ""),
            tax=parse_price(self.locators.tax_label.text_content() or ""),
            total=parse_price(self.locators.total_label.text_content() or ""),
        )
