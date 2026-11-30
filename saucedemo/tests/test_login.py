import re

import allure
import pytest
from playwright.sync_api import Page, expect

from saucedemo.methods.header_methods import HeaderMethods
from saucedemo.methods.inventory_methods import InventoryMethods
from saucedemo.methods.login_methods import LoginMethods
from saucedemo.methods.testdata import PASSWORD, Users
from saucedemo.page.inventory_page import InventoryPage
from saucedemo.page.login_page import LoginPage


@allure.feature("Login")
class TestLogin:
    @pytest.fixture(autouse=True)
    def _open_login_page(self, login: LoginMethods) -> None:
        login.open()

    @pytest.mark.smoke
    @allure.severity(allure.severity_level.CRITICAL)
    def test_standard_user_can_log_in(self, login: LoginMethods, header: HeaderMethods, page: Page) -> None:
        login.login(Users.STANDARD, PASSWORD)
        expect(page).to_have_url(re.compile(re.escape(InventoryPage.path) + "$"))
        expect(header.locators.title).to_have_text("Products")

    def test_locked_out_user_sees_an_error(self, login: LoginMethods) -> None:
        login.login(Users.LOCKED_OUT, PASSWORD)
        expect(login.locators.error_message).to_have_text("Epic sadface: Sorry, this user has been locked out.")

    def test_wrong_password_shows_an_error(self, login: LoginMethods) -> None:
        login.login(Users.STANDARD, "wrong_password")
        expect(login.locators.error_message).to_have_text(
            "Epic sadface: Username and password do not match any user in this service"
        )

    def test_username_is_required(self, login: LoginMethods) -> None:
        login.login("", PASSWORD)
        expect(login.locators.error_message).to_have_text("Epic sadface: Username is required")

    def test_password_is_required(self, login: LoginMethods) -> None:
        login.login(Users.STANDARD, "")
        expect(login.locators.error_message).to_have_text("Epic sadface: Password is required")

    def test_inventory_page_is_not_reachable_without_logging_in(
        self, inventory: InventoryMethods, login: LoginMethods
    ) -> None:
        inventory.open()
        expect(login.locators.error_message).to_contain_text(
            "You can only access '/inventory.html' when you are logged in."
        )

    def test_user_can_log_out(self, login: LoginMethods, header: HeaderMethods, page: Page) -> None:
        login.login(Users.STANDARD, PASSWORD)
        header.logout()
        expect(page).to_have_url(re.compile(re.escape(LoginPage.path) + "$"))
        expect(login.locators.login_button).to_be_visible()
