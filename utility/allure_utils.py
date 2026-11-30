"""Allure helpers shared by every application's tests.

Labels that are fixed for a whole class or test (feature, severity, tags) use the allure decorators
directly, e.g. ``@allure.feature("Login")``. These helpers cover what has to happen at run time.
"""

import json
from collections.abc import Mapping
from typing import Any

import allure
from playwright.sync_api import Page


def attach_screenshot(page: Page, name: str = "Screenshot") -> None:
    """Attaches a full-page screenshot to the report."""
    allure.attach(page.screenshot(full_page=True), name=name, attachment_type=allure.attachment_type.PNG)


def attach_text(name: str, text: str) -> None:
    allure.attach(text, name=name, attachment_type=allure.attachment_type.TEXT)


def attach_json(name: str, data: Any) -> None:
    allure.attach(
        json.dumps(data, indent=2, ensure_ascii=False), name=name, attachment_type=allure.attachment_type.JSON
    )


def parameters(row: Mapping[str, str]) -> None:
    """Shows each column of a data-driven row as a parameter on the test in the report."""
    for name, value in row.items():
        allure.dynamic.parameter(name, value)
