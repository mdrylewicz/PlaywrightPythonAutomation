import re

from playwright.sync_api import Locator, Page


class HomePage:
    """Locators for the Shady Meadows B&B home page."""

    path = "/"
    # The browser loads the room list from this endpoint after the page opens.
    rooms_endpoint = "**/ui-api/room"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.rooms_section = page.locator("#rooms")
        # The site has no test IDs on room cards; the component class is the most stable hook.
        self.room_cards = page.locator(".room-card")

    def room_card(self, type: str) -> Locator:
        """The room card whose title is the given room type, e.g. "Double"."""
        return self.room_cards.filter(has=self.page.get_by_role("heading", name=type, exact=True))

    def room_price(self, card: Locator) -> Locator:
        return card.get_by_text(re.compile(r"£\d+"))
