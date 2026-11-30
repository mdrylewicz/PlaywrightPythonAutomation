"""Shady Meadows B&B (Restful Booker Platform) fixtures: the UI is checked against its public API."""

import os
from collections.abc import Generator
from typing import Any

import allure
import pytest
from playwright.sync_api import Page, Playwright

from shadymeadows.methods.home_methods import HomeMethods
from shadymeadows.methods.room_api import RoomApi

BASE_URL = os.environ.get("BASE_URL_SHADYMEADOWS", "https://automationintesting.online")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    return {**browser_context_args, "base_url": BASE_URL}


@pytest.fixture(autouse=True)
def _app_setup() -> None:
    allure.dynamic.epic("Shady Meadows B&B")


@pytest.fixture
def home(page: Page) -> HomeMethods:
    return HomeMethods(page)


@pytest.fixture
def room_api(playwright: Playwright) -> Generator[RoomApi, None, None]:
    context = playwright.request.new_context(base_url=BASE_URL)
    yield RoomApi(context)
    context.dispose()
