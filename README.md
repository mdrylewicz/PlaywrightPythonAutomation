# Playwright Python Automation

[![CI](https://github.com/mdrylewicz/PlaywrightPythonAutomation/actions/workflows/ci.yml/badge.svg)](https://github.com/mdrylewicz/PlaywrightPythonAutomation/actions/workflows/ci.yml)
[![Regression](https://github.com/mdrylewicz/PlaywrightPythonAutomation/actions/workflows/regression.yml/badge.svg)](https://github.com/mdrylewicz/PlaywrightPythonAutomation/actions/workflows/regression.yml)
![Playwright](https://img.shields.io/badge/Playwright-1.65-2EAD33?logo=playwright&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![mypy](https://img.shields.io/badge/mypy-strict-2A6DB2)

A UI and API test automation framework built with **Playwright for Python** and **pytest**. It tests public demo apps and APIs, and shows how I structure a suite that is easy to read, extend and run in CI:

- **Page Object Model** with a clear split between *locators*, *actions* and *tests*
- **Multiple applications** in one repo, each fully self-contained
- **API tests** with Playwright's `APIRequestContext`, plus UI tests checked against the API and UI tests fed mocked API data
- **Data-driven tests** read row by row from an **Excel (.xlsx)** workbook
- **Allure reporting** with readable steps, labels, parameters and failure screenshots
- **Cross-browser** runs (Chromium, Firefox, WebKit) and **parallel** execution with pytest-xdist
- **Gated CI**: lint, type check and the smoke suite must pass on every pull request; nightly full regression
- **Distributed execution**: the regression suite is split across 4 parallel runners in the Playwright Docker image, with results merged into one report
- **CI pipelines** for GitHub Actions and Jenkins
- **Fully typed** code, checked with `mypy --strict` and linted with Ruff before any test runs

There is also a [TypeScript version of this framework](https://github.com/mdrylewicz/PlaywrightTypeScriptAutomation) with the same apps, structure and tests.

| | |
|---|---|
| **Language** | Python 3.11+ (type hints throughout, `mypy --strict`) |
| **Test runner** | pytest 9 + pytest-playwright (Playwright 1.65, sync API) |
| **Parallel / sharding** | pytest-xdist (workers), pytest-split (CI runners) |
| **Reporting** | Allure 3 (allure-pytest), JUnit XML |
| **Test data** | Excel workbooks via openpyxl |
| **Quality gate** | Ruff (lint + format), mypy |
| **CI** | GitHub Actions (PR gate + sharded nightly regression), Jenkins (declarative pipeline) |
| **Tests** | 59 tests: 54 browser tests × 2 browsers locally (× 3 in CI) + 5 API tests = 113 runs (167 in CI) |

![Allure report: 113 passed tests grouped by application](docs/images/allure-report.png)

*Allure report from a local run. See [Reporting](#reporting) for how to generate it.*

---

## Applications under test

| App | URL | What's covered |
|---|---|---|
| **Sauce Demo** | https://www.saucedemo.com | Login (valid, locked-out, invalid and missing credentials, logout, protected routes), product sorting, cart badge, cart management, full checkout, form validation, price/tax/total calculation |
| **TodoMVC** | https://demo.playwright.dev/todomvc/ | Adding, completing, editing and deleting todos, "mark all", "clear completed", filters, browser history, persistence across reload, plus Excel-driven input cases (unicode, HTML, whitespace, long text…) |
| **Restful Booker API** | https://restful-booker.herokuapp.com | REST API only: health check, listing and filtering bookings, response schema, 404 handling |
| **Shady Meadows B&B** | https://automationintesting.online | Rooms on the home page compared against the public room API, and the UI rendering mocked API responses |

---

## Project structure

Each application has the same three folders, so a new app follows the same pattern. API-only apps have no `page/` folder.

```
.
├── saucedemo/
│   ├── conftest.py      # Base URL + fixtures that hand the methods classes to tests
│   ├── page/            # Locators only: where things are on the page
│   ├── methods/         # Actions: what a user does (login, add to cart, checkout…)
│   │   └── testdata.py  #   users, products, customer details
│   └── tests/           # Tests: what we verify
├── todomvc/
│   ├── data/            # todo-data.xlsx, one sheet per data-driven scenario
│   ├── page/
│   ├── methods/
│   └── tests/
├── shadymeadows/        # UI + API: page/, methods/ (incl. RoomApi client), tests/
├── restfulbooker/       # API only
│   ├── methods/         #   BookingApi client built on Playwright's APIRequestContext
│   └── tests/
├── utility/             # Shared across all apps
│   ├── allure_utils.py  #   attachments and parameters for Allure
│   ├── excel.py         #   reads .xlsx sheets into rows
│   └── step.py          #   @step() decorator for readable report steps
├── conftest.py          # Browsers, CI retries, readable report titles, failure screenshots
├── pyproject.toml       # pytest, Ruff and mypy settings
├── requirements.txt     # Pinned dependencies
├── Makefile             # Shortcuts: make install / check / test / smoke / test-allure
├── Jenkinsfile
├── .github/workflows/   # ci.yml (PR gate), regression.yml (nightly, sharded)
└── allurerc.json        # Allure report settings
```

---

## How the layers fit together

The framework separates **where** elements are, **how** a user interacts with them, and **what** a test checks. When the UI changes, you usually only edit one file in `page/`.

**1. `page/`: locators only, no actions**

```python
class LoginPage:
    path = "/"

    def __init__(self, page: Page) -> None:
        self.username_input = page.get_by_test_id("username")
        self.password_input = page.get_by_test_id("password")
        self.login_button = page.get_by_test_id("login-button")
        self.error_message = page.get_by_test_id("error")
```

**2. `methods/`: user actions, built on the locators**

Each action is wrapped with `@step()`, so it shows up as a named step in the Allure report. Placeholders are the method's parameter names.

```python
class LoginMethods:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.locators = LoginPage(page)

    @step('Log in with username "{username}"')
    def login(self, username: str, password: str) -> None:
        self.locators.username_input.fill(username)
        self.locators.password_input.fill(password)
        self.locators.login_button.click()
```

**3. `tests/`: readable tests, no selectors**

Methods classes are injected as [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) from the app's `conftest.py`, so tests don't need setup code.

```python
def test_locked_out_user_sees_an_error(self, login: LoginMethods) -> None:
    login.login(Users.LOCKED_OUT, PASSWORD)
    expect(login.locators.error_message).to_have_text("Epic sadface: Sorry, this user has been locked out.")
```

---

## Getting started

### Prerequisites

- [Python](https://www.python.org/) **3.11 or newer**
- Git
- [Node.js](https://nodejs.org/) **only to build the Allure report** (Allure 3 runs through `npx`)

### Install

```bash
git clone https://github.com/mdrylewicz/PlaywrightPythonAutomation.git
cd PlaywrightPythonAutomation
make install        # creates .venv, installs requirements.txt, downloads Chromium + Firefox
source .venv/bin/activate
```

Without `make`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install --with-deps chromium firefox   # --with-deps adds OS libraries on Ubuntu/Debian
```

### Run the tests

```bash
pytest
```

Tests run **headless** and **in parallel** (one worker per CPU core) by default. Results go to `allure-results/` and `reports/junit.xml`; traces, videos and screenshots of failed tests go to `test-results/`.

---

## Running tests

| Command | What it does |
|---|---|
| `pytest` | Run everything, all apps and browsers |
| `pytest -m smoke` | Only the smoke tests: critical paths, runs in seconds |
| `pytest saucedemo` | Only Sauce Demo (likewise `todomvc`, `shadymeadows`) |
| `pytest restfulbooker` | Only the API tests (no browser) |
| `pytest --browser firefox` | One browser (repeat the option for several) |
| `pytest --headed -n 0` | Visible browser windows, one at a time |
| `make check` | Lint + format check + type check (no tests) |
| `make test-allure` | Run the tests, then build the Allure report |
| `playwright codegen https://www.saucedemo.com` | Record actions in a browser to help write locators |

**Smoke tests** are marked with a pytest marker. Add it to make any test part of the smoke suite:

```python
@pytest.mark.smoke
def test_user_can_complete_a_purchase(self, checkout: CheckoutMethods) -> None: ...
```

**A single test**, by name or by node ID:

```bash
pytest -k "log_out" --browser chromium --headed -n 0
pytest "saucedemo/tests/test_login.py::TestLogin::test_user_can_log_out[chromium]" --headed -n 0
```

**Debugging:** run with `PWDEBUG=1` (and `-n 0`) to open the Playwright Inspector and pause before each action. To inspect a failure after the fact: `playwright show-trace test-results/<test>/trace.zip`.

> **Browsers:** Chromium and Firefox run by default everywhere. WebKit is added automatically only when `CI` is set, because WebKit needs system libraries that some Linux distributions don't ship. To include it locally on macOS, Windows or Ubuntu: `CI=true pytest`, or `pytest --browser webkit`.

---

## API testing

API tests use Playwright's [`APIRequestContext`](https://playwright.dev/python/docs/api-testing), so they need no extra HTTP library and run without a browser. API clients live in `methods/`, like the UI actions, and are injected through fixtures:

```python
class BookingApi:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    @step("GET /booking/{booking_id}")
    def get_booking(self, booking_id: int) -> APIResponse:
        return self.request.get(f"/booking/{booking_id}")
```

```python
def test_an_unknown_booking_returns_404(self, booking_api: BookingApi) -> None:
    response = booking_api.get_booking(999_999_999)
    assert response.status == 404
```

Three kinds of tests use the API:

| Kind | Where | What it shows |
|---|---|---|
| **Pure API** | [`restfulbooker/tests/test_booking_api.py`](restfulbooker/tests/test_booking_api.py) | Status codes, headers, response schema, query filters, error handling |
| **API to UI** | [`shadymeadows/tests/test_rooms.py`](shadymeadows/tests/test_rooms.py) | Reads the rooms from the API, then checks every room, price and feature is shown in the UI |
| **Mocked API** | [`shadymeadows/tests/test_rooms.py`](shadymeadows/tests/test_rooms.py) | Intercepts the browser's room request with `page.route()` and serves known data, so the UI is tested with exact inputs, including the empty state |

These tests are **read-only on purpose**: the APIs are shared public demos, so the suite doesn't create or change other people's data.

---

## Data-driven tests (Excel)

Static inputs for TodoMVC live in [`todomvc/data/todo-data.xlsx`](todomvc/data/todo-data.xlsx). **Every row becomes its own test**, so QA can add cases in Excel without touching code.

| Sheet | Columns | Used for |
|---|---|---|
| `Todos` | `title` | Default todo list shared by the regular tests |
| `AddTodo` | `run`, `testName`, `input`, `expectedTitles`, `expectedCount` | Input handling: unicode, HTML, whitespace, empty, long text… |
| `EditTodo` | `run`, `testName`, `original`, `newText`, `key`, `expectedTitle` | Editing with Enter / Escape, trimming, clearing |
| `Filters` | `run`, `testName`, `todos`, `completed`, `filter`, `expectedVisible`, `expectedCount` | All / Active / Completed combinations |

**Conventions:**
- **`testName`** becomes the test ID and report title, so it must be unique within a sheet.
- **`run`:** set it to `N` to switch a row off without deleting it.
- **Lists in one cell** are separated with `;`, e.g. `milk; eggs; bread`.
- **A blank expected cell** means "nothing", e.g. no todos shown, or the counter hidden.

How a sheet becomes tests ([`todomvc/tests/test_todo_data.py`](todomvc/tests/test_todo_data.py)):

```python
@pytest.mark.parametrize("row", rows("AddTodo"))
def test_add_todo(todo: TodoMethods, row: Row) -> None:
    parameters(row)  # shows the row's values in the Allure report
    todo.add(row["input"])
    expect(todo.locators.item_titles).to_have_text(split_list(row["expectedTitles"]))
```

The reader in [`utility/excel.py`](utility/excel.py) is generic: `read_sheet(file, sheet_name)` returns one dict per row, so any app can use it.

---

## Reporting

### Allure

```bash
make test-allure     # run all tests, then build the report (even if some failed)
make allure-open     # serve the report in your browser
```

Each pytest run starts with a clean `allure-results/` (`--clean-alluredir`). The report itself is built by the Allure 3 CLI through `npx`, which is why Node.js is needed for this step only.

What the Allure report shows:

- **Epics** per application and **features** per area (Login, Cart, Filtering…), with **severity** on critical paths
- **Readable titles** generated from test names: `test_user_can_log_out[firefox]` becomes *User can log out*, and data-driven rows become *Add todo (unicode and emoji)*
- **Readable steps** from the `@step()` decorator, e.g. *Complete order → Fill in customer information Test User 12345 → Continue to overview → Finish order*; setup done in fixtures shows under *Set up*
- **Parameters** for each data-driven row, plus the browser
- **Screenshot** attached automatically to failed UI tests
- **Environment** info (OS, Python version, browsers, CI)

Helpers for your own tests are in [`utility/allure_utils.py`](utility/allure_utils.py): `attach_screenshot()`, `attach_json()`, `attach_text()`, `parameters()`. Static labels use the allure decorators directly, e.g. `@allure.feature("Login")`.

### JUnit XML

Written to `reports/junit.xml` for CI servers.

### Traces, videos and screenshots

For failed tests, pytest-playwright keeps a trace, a video and a screenshot in `test-results/` (`--tracing`, `--video`, `--screenshot` in `pyproject.toml`).

---

## Continuous integration

### GitHub Actions: quality gates

Two workflows split fast feedback from full coverage:

| Workflow | Runs on | Jobs | Purpose |
|---|---|---|---|
| [`ci.yml`](.github/workflows/ci.yml) | Every pull request and push to `main` | **Lint and type check** → **Smoke tests** (`-m smoke`) | Fast gate: blocks merging broken code |
| [`regression.yml`](.github/workflows/regression.yml) | Nightly at 03:00 UTC, or on demand | **Lint and type check** → **Tests** × 4 shards → **Merge reports** | Full suite, every app and browser |

```
Pull request:  Lint + type check ──► Smoke tests                 (must pass to merge)

Nightly:       Lint + type check ──► Tests shard 1/4 ─┐
                                 ├─► Tests shard 2/4 ─┤
                                 ├─► Tests shard 3/4 ─┼─► Merge reports ──► Allure
                                 └─► Tests shard 4/4 ─┘
```

**How it scales:**
- **Docker:** test jobs run in the official `mcr.microsoft.com/playwright/python` image, so Python, browsers and system libraries are identical on every runner, including WebKit.
- **Two levels of parallelism:** pytest-split's `--splits 4 --group N` divides the suite across 4 runners, and pytest-xdist runs each runner's share on all its CPU cores. Adding runners is a one-line change to the matrix.
- **Merged report:** each shard uploads its Allure results. The last job merges them into one Allure report, downloadable from the run's **Artifacts**. Each shard also uploads its JUnit XML, and traces/videos when something failed.
- **No early stop:** `fail-fast: false` lets every shard finish, so one failure doesn't hide the others.
- **Retries:** in CI, failed tests are retried up to 2 times (pytest-rerunfailures), so the report separates flaky tests from real failures.

**Branch protection.** The PR gate is enforced in GitHub, not just reported. In the repo, go to *Settings → Branches → Add branch ruleset* (or *Add rule*) for `main` and turn on:
- **Require a pull request before merging**
- **Require status checks to pass**, then select **Lint and type check** and **Smoke tests**
- **Require branches to be up to date before merging**

With this on, GitHub disables the merge button until both checks pass.

### Jenkins

The [`Jenkinsfile`](Jenkinsfile) is a declarative pipeline that runs inside the same Playwright Python Docker image.

**Stages:** Install → Lint and type check → Test → publish JUnit + Allure, and archive traces, videos and screenshots of failures.

**Build parameters:**

| Parameter | Options |
|---|---|
| `SUITE` | smoke, regression |
| `APP` | all, saucedemo, todomvc, shadymeadows, restfulbooker |
| `BROWSER` | all, chromium, firefox, webkit (API tests run once, whatever is chosen) |
| `KEYWORD` | Optional pytest `-k` expression |
| `WORKERS` | Parallel workers (default 2) |

**Build result:**
- **Unstable** (yellow): some tests failed. The reports are still published.
- **Failed** (red): the pipeline broke before producing results, e.g. install, lint or type-check errors.

**Jenkins requirements:**
- **Plugins:** Docker Pipeline, JUnit, Allure, Workspace Cleanup, Timestamper, AnsiColor.
- **Allure tool:** under *Manage Jenkins → Tools → Allure Commandline*, add an installation named `allure`.

---

## Extending the framework

**Add a page to an existing app**

1. Add a locator class in `<app>/page/`.
2. Add a methods class in `<app>/methods/` and decorate its actions with `@step("…")`.
3. Add a fixture that returns it in `<app>/conftest.py`.
4. Use it in a test by naming the fixture as a parameter: `def test_something(my_new_page: MyNewPageMethods) -> None: ...`

**Add a new application**

1. Create `<app>/` with `page/`, `methods/` and `tests/`, each with an `__init__.py`.
2. Add `<app>/conftest.py` with its base URL (override `browser_context_args`), its Allure epic and its fixtures. Copy one of the existing ones.
3. Add the folder to `testpaths` and to mypy's `files` in `pyproject.toml`.
4. Optionally, add an `APP` choice in the `Jenkinsfile`.

---

## Design decisions

- **Locators and actions in separate classes.** Page classes stay a simple map of the UI. Methods classes hold the behaviour. Tests read like a script of user intent.
- **Fixtures instead of `LoginMethods(page)` in every test.** Less boilerplate, and each test gets fresh, isolated objects. Each app's fixtures live in its own `conftest.py`, so apps don't see each other's fixtures.
- **User-facing locators.** Locators use `get_by_role`, `get_by_placeholder`, `get_by_label` and test IDs rather than CSS or XPath, so tests don't break on styling changes. The one exception is Shady Meadows' room cards, which have no test IDs or roles, so they use their component class.
- **Web-first assertions** (`expect(...).to_have_text`, `to_be_visible`…). They retry automatically, so there are no manual waits or sleeps.
- **Per-app settings in each app's `conftest.py`.** Each app sets its own base URL, and each URL can be overridden with a `BASE_URL_<APP>` variable (e.g. `BASE_URL_SAUCEDEMO`) to point at another environment. Playwright for Python's test-ID attribute is a global setting, so each UI app sets its own (`data-test` / `data-testid`) before every test; that keeps it correct when one worker runs tests from different apps.
- **Browsers decided in one place.** The root `conftest.py` picks the default browsers (WebKit only in CI) and CI retries, so the same `pytest` command works locally, in GitHub Actions and in Jenkins.
- **Mocking with `page.route()` alongside real API checks.** The real check catches the UI and API disagreeing. The mocked one tests UI states that are hard to create on a shared server, like an empty room list.
- **Excel read at collection time.** pytest builds its test list (`parametrize`) before running anything, so data-driven rows must be known at import time.
- **Lint and type checks as a CI gate.** Ruff and `mypy --strict` are the first job in both GitHub workflows and the first stage in Jenkins, so broken code fails before any browser starts.
- **Smoke on every PR, everything nightly.** Pull requests get feedback in minutes. The full cross-browser suite runs on a schedule, where its extra time doesn't block anyone.

---

## How this was built: AI-assisted development

I built this project with **Claude Code** (Anthropic's coding agent) as a pair programmer. It is a port of my [TypeScript framework](https://github.com/mdrylewicz/PlaywrightTypeScriptAutomation), where I set the requirements and the architecture: the `page/` / `methods/` / `tests/` split, one folder per application, Excel-driven data, Allure reporting, Jenkins and the gated, sharded CI.

For this version, Claude translated that design into idiomatic Python and pytest (fixtures in `conftest.py`, markers, parametrize, pytest-xdist and pytest-split instead of Playwright Test's built-ins), ran the full suite locally and the smoke suite inside the CI Docker image, and checked that the four CI shards together cover every test. I reviewed the result.
