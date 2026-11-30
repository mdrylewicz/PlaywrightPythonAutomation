"""Restful Booker fixtures. A pure REST API: no browser, so these tests run once, not once per browser.

API tests receive API clients the same way UI tests receive methods classes:
    def test_something(booking_api: BookingApi) -> None: ...
"""

import os
from collections.abc import Generator

import allure
import pytest
from playwright.sync_api import Playwright

from restfulbooker.methods.booking_api import BookingApi

BASE_URL = os.environ.get("BASE_URL_RESTFULBOOKER", "https://restful-booker.herokuapp.com")


@pytest.fixture(autouse=True)
def _app_setup() -> None:
    allure.dynamic.epic("Restful Booker API")
    allure.dynamic.tag("api")


@pytest.fixture
def booking_api(playwright: Playwright) -> Generator[BookingApi, None, None]:
    context = playwright.request.new_context(
        base_url=BASE_URL,
        extra_http_headers={"Accept": "application/json"},
    )
    yield BookingApi(context)
    context.dispose()
