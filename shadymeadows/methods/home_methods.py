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

    @step("Mock room API with {rooms}")
    def mock_rooms(self, rooms: list[Room]) -> None:
        """Serves the given rooms instead of the real API response, so the UI can be tested
        with exact, known data and without changing anything on the server. Call before open().
        """

        def handle(route: Route) -> None:
            route.fulfill(json={"rooms": rooms})

        self.page.route(HomePage.rooms_endpoint, handle)
