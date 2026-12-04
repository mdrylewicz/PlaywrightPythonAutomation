from typing import cast

from playwright.sync_api import Page, Route

from shadymeadows.methods.room_api import Room
from shadymeadows.page.home_page import HomePage
from utility.step import step


class HomeMethods:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.locators = HomePage(page)

    @step("Open home page")
    def open(self) -> None:
        self.page.goto(HomePage.path)

    @step("Open home page and capture the rooms it loads")
    def open_and_capture_rooms(self) -> list[Room]:
        """Opens the home page and returns the exact room list the browser received.

        The public demo is shared and reset by other users, so a separate API call made a moment
        earlier can disagree with what the page renders. Asserting against the page's own response
        removes that race.
        """
        with self.page.expect_response(HomePage.rooms_endpoint) as response_info:
            self.page.goto(HomePage.path)
        response = response_info.value
        if not response.ok:
            raise AssertionError(f"{response.url} failed: {response.status}")
        return cast(list[Room], response.json()["rooms"])

    @step("Mock room API with {rooms}")
    def mock_rooms(self, rooms: list[Room]) -> None:
        """Serves the given rooms instead of the real API response, so the UI can be tested
        with exact, known data and without changing anything on the server. Call before open().
        """

        def handle(route: Route) -> None:
            route.fulfill(json={"rooms": rooms})

        self.page.route(HomePage.rooms_endpoint, handle)
