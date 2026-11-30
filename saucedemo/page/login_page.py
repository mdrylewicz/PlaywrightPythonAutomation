from playwright.sync_api import Page


class LoginPage:
    path = "/"

    def __init__(self, page: Page) -> None:
        self.username_input = page.get_by_test_id("username")
        self.password_input = page.get_by_test_id("password")
        self.login_button = page.get_by_test_id("login-button")
        self.error_message = page.get_by_test_id("error")
