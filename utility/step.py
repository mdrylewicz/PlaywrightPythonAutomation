"""@step decorator: shows methods-class calls as named steps in the Allure report."""

import functools
import inspect
from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

import allure

P = ParamSpec("P")
R = TypeVar("R")


def step(title: str | None = None) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Wraps a methods-class function in an Allure step.

        @step("Log in as {username}")   -> "Log in as standard_user"
        @step()                          -> "LoginMethods.login_as(standard_user)"

    Placeholders are the method's parameter names. A *args parameter is shown comma separated.
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        signature = inspect.signature(func)

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = signature.bind(*args, **kwargs)
            bound.apply_defaults()
            values = {name: _format(value) for name, value in bound.arguments.items() if name != "self"}
            if title is not None:
                name = title.format(**values)
            else:
                owner = type(args[0]).__name__ if args else ""
                name = f"{owner}.{func.__name__}({', '.join(values.values())})"
            with allure.step(name):
                return func(*args, **kwargs)

        return wrapper

    return decorator


def _format(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (tuple, list)):
        return ", ".join(_format(item) for item in value)
    return str(value)
