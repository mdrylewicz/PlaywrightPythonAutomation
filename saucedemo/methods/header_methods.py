from playwright.sync_api import Page

from saucedemo.page.header_page import HeaderPage
from utility.step import step


class HeaderMethods:
    def __init__(self, page: Page) -> None:
        self.locators = HeaderPage(page)

    @step("Open cart")
    def open_cart(self) -> None:
        self.locators.cart_link.click()

    @step("Log out")
    def logout(self) -> None:
        self.locators.menu_button.click()
        self.locators.logout_link.click()
