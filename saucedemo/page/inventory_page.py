from playwright.sync_api import Locator, Page


class InventoryPage:
    path = "/inventory.html"

    def __init__(self, page: Page) -> None:
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.sort_dropdown = page.get_by_test_id("product-sort-container")

    def item(self, name: str) -> Locator:
        """The product card with the given name."""
        return self.items.filter(has=self.item_names.get_by_text(name, exact=True))

    def add_to_cart_button(self, name: str) -> Locator:
        return self.item(name).get_by_role("button", name="Add to cart")

    def remove_button(self, name: str) -> Locator:
        return self.item(name).get_by_role("button", name="Remove")
