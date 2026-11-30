import re

import allure
import pytest
from playwright.sync_api import Page, expect

from todomvc.methods.testdata import TODOS
from todomvc.methods.todo_methods import TodoMethods

COMPLETED = re.compile(r"completed")


@allure.feature("Adding todos")
class TestAddingTodos:
    @pytest.mark.smoke
    def test_adds_a_single_todo(self, todo: TodoMethods) -> None:
        todo.add(TODOS[0])
        expect(todo.locators.item_titles).to_have_text([TODOS[0]])
        expect(todo.locators.new_todo_input).to_be_empty()

    def test_adds_several_todos_in_order(self, todo: TodoMethods) -> None:
        todo.add(*TODOS)
        expect(todo.locators.item_titles).to_have_text(TODOS)


@allure.feature("Completing todos")
class TestCompletingTodos:
    @pytest.fixture(autouse=True)
    def _three_todos(self, todo: TodoMethods) -> None:
        todo.add(*TODOS)

    @pytest.mark.smoke
    def test_marks_a_todo_as_completed(self, todo: TodoMethods) -> None:
        todo.complete(TODOS[0])
        expect(todo.locators.item(TODOS[0])).to_have_class(COMPLETED)
        expect(todo.locators.item(TODOS[1])).not_to_have_class(COMPLETED)

    def test_unmarks_a_completed_todo(self, todo: TodoMethods) -> None:
        todo.complete(TODOS[0])
        todo.uncomplete(TODOS[0])
        expect(todo.locators.item(TODOS[0])).not_to_have_class(COMPLETED)

    def test_mark_all_as_complete_completes_every_todo(self, todo: TodoMethods) -> None:
        todo.complete_all()
        expect(todo.locators.items).to_have_class([COMPLETED] * len(TODOS))

    def test_item_counter_shows_how_many_are_left(self, todo: TodoMethods) -> None:
        expect(todo.locators.item_count).to_have_text("3 items left")
        todo.complete(TODOS[0], TODOS[1])
        expect(todo.locators.item_count).to_have_text("1 item left")

    def test_clear_completed_removes_completed_todos(self, todo: TodoMethods) -> None:
        todo.complete(TODOS[1])
        todo.clear_completed()
        expect(todo.locators.item_titles).to_have_text([TODOS[0], TODOS[2]])
        expect(todo.locators.clear_completed_button).to_be_hidden()


@allure.feature("Editing and deleting")
class TestEditingAndDeleting:
    def test_deletes_a_todo(self, todo: TodoMethods) -> None:
        todo.add(*TODOS)
        todo.delete(TODOS[0])
        expect(todo.locators.item_titles).to_have_text([TODOS[1], TODOS[2]])


@allure.feature("Filtering")
class TestFiltering:
    def test_browser_back_returns_to_the_previous_filter(self, todo: TodoMethods, page: Page) -> None:
        todo.add(*TODOS)
        todo.complete(TODOS[1])
        todo.filter("Active")
        todo.filter("Completed")
        page.go_back()
        expect(todo.locators.item_titles).to_have_text([TODOS[0], TODOS[2]])


@allure.feature("Persistence")
class TestPersistence:
    def test_todos_and_their_state_survive_a_reload(self, todo: TodoMethods, page: Page) -> None:
        todo.add(TODOS[0], TODOS[1])
        todo.complete(TODOS[0])
        page.reload()
        expect(todo.locators.item_titles).to_have_text([TODOS[0], TODOS[1]])
        expect(todo.locators.item_checkbox(TODOS[0])).to_be_checked()
