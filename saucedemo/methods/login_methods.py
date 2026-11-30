from playwright.sync_api import Page

from saucedemo.methods.testdata import PASSWORD, Users
from saucedemo.page.login_page import LoginPage
from utility.step import step


class LoginMethods:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.locators = LoginPage(page)

    @step("Open login page")
    def open(self) -> None:
        self.page.goto(LoginPage.path)

    @step('Log in with username "{username}"')
    def login(self, username: str, password: str) -> None:
        self.locators.username_input.fill(username)
        self.locators.password_input.fill(password)
        self.locators.login_button.click()

    @step("Log in as {username}")
    def login_as(self, username: str = Users.STANDARD) -> None:
        """Open the login page and sign in with one of the demo accounts."""
        self.open()
        self.login(username, PASSWORD)
