from playwright.sync_api import Locator, Page


class CartPage:
    path = "/cart.html"

    def __init__(self, page: Page) -> None:
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.checkout_button = page.get_by_test_id("checkout")
        self.continue_shopping_button = page.get_by_test_id("continue-shopping")

    def remove_button(self, name: str) -> Locator:
        return self.items.filter(has=self.item_names.get_by_text(name, exact=True)).get_by_role("button", name="Remove")
