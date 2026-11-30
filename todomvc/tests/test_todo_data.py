"""Data-driven tests: every row in todomvc/data/todo-data.xlsx becomes one test.

Add, change or switch off rows (run = N) in Excel; no code change needed.
"""

import re
from typing import Literal, cast

import allure
import pytest
from playwright.sync_api import Page, expect

from todomvc.methods.testdata import Row, rows, split_list
from todomvc.methods.todo_methods import TodoMethods
from todomvc.page.todo_page import Filter
from utility.allure_utils import parameters

pytestmark = allure.tag("data-driven")


@allure.feature("Adding todos")
@pytest.mark.parametrize("row", rows("AddTodo"))
def test_add_todo(todo: TodoMethods, row: Row) -> None:
    parameters(row)

    todo.add(row["input"])

    expect(todo.locators.item_titles).to_have_text(split_list(row["expectedTitles"]))
    if row["expectedCount"]:
        expect(todo.locators.item_count).to_have_text(row["expectedCount"])
    else:
        expect(todo.locators.item_count).to_be_hidden()


@allure.feature("Editing and deleting")
@pytest.mark.parametrize("row", rows("EditTodo"))
def test_edit_todo(todo: TodoMethods, row: Row) -> None:
    parameters(row)

    todo.add(row["original"])
    todo.edit(row["original"], row["newText"], cast(Literal["Enter", "Escape"], row["key"]))

    expect(todo.locators.item_titles).to_have_text([row["expectedTitle"]] if row["expectedTitle"] else [])


@allure.feature("Filtering")
@pytest.mark.parametrize("row", rows("Filters"))
def test_filter_todos(todo: TodoMethods, page: Page, row: Row) -> None:
    parameters(row)
    filter = cast(Filter, row["filter"])

    todo.add(*split_list(row["todos"]))
    todo.complete(*split_list(row["completed"]))
    todo.filter(filter)

    fragment = "" if filter == "All" else filter.lower()
    expect(page).to_have_url(re.compile(f"#/{fragment}$"))
    expect(todo.locators.item_titles).to_have_text(split_list(row["expectedVisible"]))
    expect(todo.locators.item_count).to_have_text(row["expectedCount"])
