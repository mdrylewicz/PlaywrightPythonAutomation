from typing import Literal

from playwright.sync_api import Locator, Page

Filter = Literal["All", "Active", "Completed"]


class TodoPage:
    # Relative to the base URL https://demo.playwright.dev/todomvc/
    path = "#/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.new_todo_input = page.get_by_placeholder("What needs to be done?")
        self.items = page.get_by_test_id("todo-item")
        self.item_titles = page.get_by_test_id("todo-title")
        self.toggle_all = page.get_by_label("Mark all as complete")
        self.item_count = page.get_by_test_id("todo-count")
        self.clear_completed_button = page.get_by_role("button", name="Clear completed")

    def item(self, title: str) -> Locator:
        return self.items.filter(has=self.page.get_by_test_id("todo-title").get_by_text(title, exact=True))

    def item_checkbox(self, title: str) -> Locator:
        return self.item(title).get_by_role("checkbox", name="Toggle Todo")

    def item_delete_button(self, title: str) -> Locator:
        return self.item(title).get_by_role("button", name="Delete")

    def edit_input(self) -> Locator:
        """The text box shown after double-clicking an item."""
        return self.items.get_by_role("textbox", name="Edit")

    def filter_link(self, filter: Filter) -> Locator:
        return self.page.get_by_role("link", name=filter, exact=True)
