from playwright.sync_api import Page

from saucedemo.page.cart_page import CartPage
from utility.step import step


class CartMethods:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.locators = CartPage(page)

    @step("Open cart page")
    def open(self) -> None:
        self.page.goto(CartPage.path)

    @step("Read cart items")
    def get_item_names(self) -> list[str]:
        return self.locators.item_names.all_text_contents()

    @step("Remove {name} from cart")
    def remove(self, name: str) -> None:
        self.locators.remove_button(name).click()

    @step("Go to checkout")
    def checkout(self) -> None:
        self.locators.checkout_button.click()

    @step("Continue shopping")
    def continue_shopping(self) -> None:
        self.locators.continue_shopping_button.click()
