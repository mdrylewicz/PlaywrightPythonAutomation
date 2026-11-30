from typing import Literal

from playwright.sync_api import Page

from todomvc.page.todo_page import Filter, TodoPage
from utility.step import step


class TodoMethods:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.locators = TodoPage(page)

    @step("Open TodoMVC")
    def open(self) -> None:
        self.page.goto(TodoPage.path)

    @step("Add todo: {titles}")
    def add(self, *titles: str) -> None:
        for title in titles:
            self.locators.new_todo_input.fill(title)
            self.locators.new_todo_input.press("Enter")

    @step("Complete todo: {titles}")
    def complete(self, *titles: str) -> None:
        for title in titles:
            self.locators.item_checkbox(title).check()

    @step("Un-complete todo: {titles}")
    def uncomplete(self, *titles: str) -> None:
        for title in titles:
            self.locators.item_checkbox(title).uncheck()

    @step("Mark all as complete")
    def complete_all(self) -> None:
        self.locators.toggle_all.check()

    @step('Delete todo "{title}"')
    def delete(self, title: str) -> None:
        self.locators.item(title).hover()
        self.locators.item_delete_button(title).click()

    @step('Edit todo "{title}" to "{new_title}"')
    def edit(self, title: str, new_title: str, confirm_key: Literal["Enter", "Escape"] = "Enter") -> None:
        """Double-click to edit, type the new text, then confirm with Enter (or cancel with Escape)."""
        self.locators.item(title).dblclick()
        self.locators.edit_input().fill(new_title)
        self.locators.edit_input().press(confirm_key)

    @step("Filter: {filter}")
    def filter(self, filter: Filter) -> None:
        self.locators.filter_link(filter).click()

    @step("Clear completed")
    def clear_completed(self) -> None:
        self.locators.clear_completed_button.click()
