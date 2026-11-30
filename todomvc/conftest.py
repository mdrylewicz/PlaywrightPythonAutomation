"""TodoMVC fixtures. Tests receive the methods classes by name:

def test_something(todo: TodoMethods) -> None: ...
"""

import os
from typing import Any

import allure
import pytest
from playwright.sync_api import Page, Playwright

from todomvc.methods.todo_methods import TodoMethods

# Trailing slash matters: page paths like "#/active" resolve against it.
BASE_URL = os.environ.get("BASE_URL_TODOMVC", "https://demo.playwright.dev/todomvc/")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    return {**browser_context_args, "base_url": BASE_URL}


@pytest.fixture(autouse=True)
def _app_setup(playwright: Playwright) -> None:
    allure.dynamic.epic("TodoMVC")
    playwright.selectors.set_test_id_attribute("data-testid")


@pytest.fixture
def todo(page: Page) -> TodoMethods:
    """TodoMethods with the app already open."""
    methods = TodoMethods(page)
    methods.open()
    return methods
