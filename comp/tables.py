"""Table DATs of the `midimap` and `panel` COMPs as cells: read, and written where they differ."""
from __future__ import annotations


def cells(table: DAT) -> list[list[str]]:
    return [[cell.val for cell in row] for row in table.rows()]


def fill(table: tableDAT, rows: list[list[str]]) -> bool:
    """Writes `rows` into a table when they differ: the changed rows, or the whole table when its shape changed.
    True when written."""
    current = cells(table)
    if current == rows:
        return False
    if [len(row) for row in current] != [len(row) for row in rows]:
        table.clear()
        table.appendRows(rows)
        return True
    for index, row in enumerate(rows):
        if current[index] != row:
            table.replaceRow(index, row)
    return True
