"""Project-wide pytest setup (the Python counterpart of playwright.config.ts).

Each application has its own conftest.py with its base URL and fixtures:
    saucedemo/conftest.py, todomvc/conftest.py, shadymeadows/conftest.py, restfulbooker/conftest.py
Everything else (browsers, retries, artifacts, reporting) is set here or in pyproject.toml.
"""

import os
import platform
from collections.abc import Generator
from pathlib import Path
from typing import Any

import allure
import pytest
from playwright.sync_api import Page

CI = bool(os.environ.get("CI"))


def pytest_configure(config: pytest.Config) -> None:
    # Default browsers when --browser isn't given. WebKit needs Ubuntu system libraries that
    # aren't available on every host (e.g. Fedora/Bazzite), so it runs by default only in CI.
    if not config.option.browser:
        config.option.browser = ["chromium", "firefox", *(["webkit"] if CI else [])]

    # Retry flaky tests on CI only (pytest-rerunfailures). An explicit --reruns wins.
    if CI and not config.option.reruns:
        config.option.reruns = 2

    _write_allure_environment(config)


def _write_allure_environment(config: pytest.Config) -> None:
    """Fills the Environment widget of the Allure report."""
    results_dir = config.option.allure_report_dir
    if not results_dir or hasattr(config, "workerinput"):  # once, from the xdist controller
        return
    path = Path(results_dir)
    path.mkdir(parents=True, exist_ok=True)
    (path / "environment.properties").write_text(
        f"OS={platform.system()} {platform.release()}\n"
        f"Python={platform.python_version()}\n"
        f"Browsers={', '.join(config.option.browser)}\n"
        f"CI={'true' if CI else 'false'}\n"
    )


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_call(item: pytest.Item) -> None:
    """Readable report titles: test_user_can_log_out[firefox] -> "User can log out".

    Parameter ids other than the browser are kept: "Add todo (simple text)".
    Set at call time because allure-pytest names the test after setup has finished.
    """
    if not isinstance(item, pytest.Function):
        return
    title = item.originalname.removeprefix("test_").replace("_", " ").capitalize()
    callspec = getattr(item, "callspec", None)
    if callspec is not None:
        browser = callspec.params.get("browser_name")
        extra = callspec.id.removeprefix(f"{browser}-") if browser else callspec.id
        if extra and extra != browser:
            title = f"{title} ({extra})"
    allure.dynamic.title(title)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Generator[None, Any, Any]:
    """On a failed UI test, attaches a screenshot of the page to the Allure report while the page is still open."""
    report = yield
    if report.when == "call" and report.failed:
        page = getattr(item, "funcargs", {}).get("page")
        if isinstance(page, Page) and not page.is_closed():
            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name="Screenshot on failure",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception as error:  # a broken page shouldn't hide the real failure
                allure.attach(str(error), name="Screenshot failed", attachment_type=allure.attachment_type.TEXT)
    return report
