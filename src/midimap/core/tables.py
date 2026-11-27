"""Shared tsv rules of the profile and map tables: a header line, `-` for a default cell, trailing cells
optional."""
from __future__ import annotations

DEFAULT = "-"


def body(cells: list[list[str]], columns: tuple[str, ...], name: str,
         required: int | None = None) -> list[tuple[int, list[str]]]:
    """Lines below the header as (line number, cells padded with `-`). Empty lines are skipped. Raises on a line with
    too many cells and on a wrong header. With `required`, the header may lack the columns after that many."""
    header = tuple(cells[0]) if cells else ()
    if len(header) < (required or len(columns)) or header != columns[:len(header)]:
        raise ValueError(f"{name}: header {cells[0] if cells else []} differs from {list(columns)}")
    lines = [(number, line) for number, line in enumerate(cells[1:], start=2) if any(line)]
    long = [number for number, line in lines if len(line) > len(columns)]
    if long:
        raise ValueError(f"{name} lines {long}: more than {len(columns)} cells")
    return [(number, [cell or DEFAULT for cell in line] + [DEFAULT] * (len(columns) - len(line))) for number, line in lines]


def trimmed(line: list[str]) -> list[str]:
    """`line` without its trailing default cells."""
    while line and line[-1] == DEFAULT:
        line = line[:-1]
    return line


def number(value: float) -> str:
    return str(int(value)) if value == int(value) else f"{value:.6g}"
