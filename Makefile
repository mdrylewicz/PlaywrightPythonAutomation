# Shortcuts for the common commands. Everything here can also be run by hand; see README.md.
# Uses the virtual environment in .venv (created by "make install").

VENV   ?= .venv
BIN    := $(VENV)/bin
ALLURE := npx --yes allure@3.33.0

.PHONY: install check lint typecheck test smoke headed allure-generate allure-open allure-report test-allure

install:          ## Create .venv, install dependencies and the Chromium + Firefox browsers
	python3 -m venv $(VENV)
	$(BIN)/pip install -r requirements.txt
	$(BIN)/playwright install chromium firefox

check: lint typecheck   ## The same quality gate CI runs before any test

lint:
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .

typecheck:
	$(BIN)/mypy

test:             ## All tests, all apps, Chromium + Firefox (pass extra pytest options with ARGS=...)
	$(BIN)/pytest $(ARGS)

smoke:
	$(BIN)/pytest -m smoke $(ARGS)

headed:           ## One worker, visible browser, e.g. make headed ARGS="saucedemo -k log_out"
	$(BIN)/pytest --headed -n 0 $(ARGS)

allure-generate:
	$(ALLURE) generate allure-results --clean

allure-open:
	$(ALLURE) open allure-report

allure-report: allure-generate allure-open

test-allure:      ## Run the tests, then build the Allure report even if some failed
	-$(BIN)/pytest $(ARGS)
	$(MAKE) allure-generate
