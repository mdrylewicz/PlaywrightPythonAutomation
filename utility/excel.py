"""Reads test data from .xlsx workbooks, one dict per row."""

import re
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

Row = dict[str, str]

_SKIP = re.compile(r"^(n|no|false|0)$", re.IGNORECASE)


def read_sheet(file_path: Path, sheet_name: str) -> list[Row]:
    """Reads one sheet of an .xlsx workbook into a list of dicts, one per row.

    The first row is the header; its cells become the keys.

    - Every value is returned as a string; empty cells are ''.
    - Fully empty rows are skipped.
    - If the sheet has a ``run`` column, rows where it is N / No / false / 0 are skipped,
      so you can switch cases off without deleting them.

    Reading happens at import time on purpose: pytest builds the test list (parametrize)
    during collection, before any test runs.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    workbook = load_workbook(file_path, read_only=True, data_only=True)
    try:
        if sheet_name not in workbook.sheetnames:
            raise KeyError(f'Sheet "{sheet_name}" not found in {file_path}. Sheets: {", ".join(workbook.sheetnames)}')
        rows = list(workbook[sheet_name].iter_rows(values_only=True))
    finally:
        workbook.close()

    if not rows:
        return []
    header = [_to_str(cell).strip() for cell in rows[0]]
    result: list[Row] = []
    for values in rows[1:]:
        if all(value is None or _to_str(value) == "" for value in values):
            continue
        row = {key: _to_str(value) for key, value in zip(header, values, strict=False) if key}
        if "run" in row and _SKIP.match(row["run"].strip()):
            continue
        result.append(row)
    return result


def split_list(cell: str, separator: str = ";") -> list[str]:
    """Splits a list cell like "milk; eggs; bread" into ["milk", "eggs", "bread"]."""
    return [item.strip() for item in cell.split(separator) if item.strip()]


def _to_str(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)
