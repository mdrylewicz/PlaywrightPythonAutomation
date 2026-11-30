from playwright.sync_api import Page


class HeaderPage:
    """Header and side menu, shown on every page after login."""

    def __init__(self, page: Page) -> None:
        self.title = page.get_by_test_id("title")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")
        self.menu_button = page.get_by_role("button", name="Open Menu")
        self.logout_link = page.get_by_test_id("logout-sidebar-link")
        self.reset_app_state_link = page.get_by_test_id("reset-sidebar-link")
