"""Shared tsv rules of the profile and map tables: a header line, `-` for a default cell, trailing cells
optional, cell ranges."""
from __future__ import annotations

import re

DEFAULT = "-"
# A cell range `[13-20]` expands the line: `k[1-8]` with `ch16ctrl[13-20]` is eight controls.
RANGE = re.compile(r"\[(\d+)-(\d+)\]")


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


def expand(cell: str) -> list[str]:
    """`k[1-3]` -> `k1`, `k2`, `k3`; a cell without a range -> itself."""
    match = RANGE.search(cell)
    if not match:
        return [cell]
    low, high = int(match[1]), int(match[2])
    return [f"{cell[:match.start()]}{value}{cell[match.end():]}" for value in range(low, high + 1)]


def trimmed(line: list[str]) -> list[str]:
    """`line` without its trailing default cells."""
    while line and line[-1] == DEFAULT:
        line = line[:-1]
    return line


def number(value: float) -> str:
    return str(int(value)) if value == int(value) else f"{value:.6g}"
