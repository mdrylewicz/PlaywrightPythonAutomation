"""Static inputs for the TodoMVC tests. They live in data/todo-data.xlsx, one sheet per scenario."""

from pathlib import Path

import pytest

from utility.excel import Row, read_sheet, split_list

DATA_FILE = Path(__file__).parent.parent / "data" / "todo-data.xlsx"

# Default todo list (sheet "Todos", column "title").
TODOS: list[str] = [row["title"] for row in read_sheet(DATA_FILE, "Todos")]


def rows(sheet: str) -> list[pytest.ParameterSet]:
    """One pytest parameter per row of the sheet, named after its testName column."""
    return [pytest.param(row, id=row["testName"]) for row in read_sheet(DATA_FILE, sheet)]


__all__ = ["DATA_FILE", "TODOS", "Row", "rows", "split_list"]
