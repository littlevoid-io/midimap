"""Colors for new rows of the map: the one used least, and not on the controls next to them."""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from littlelib.midi.surface.core.pages import onPage
from littlelib.midi.surface.core.profile import Control
from littlelib.midi.surface.core.rows import Row

# The colors a row can get (`rrggbb`), by hue. `spec/palette.json` holds the same list for the map UI.
PALETTE: tuple[str, ...] = ("ff0000", "ff8000", "ffc000", "ffff00", "80ff00", "00ff00", "00ff80", "00ffff", "0080ff",
                            "0000ff", "8000ff", "ff00ff", "ff0080")
# The palette in the order colors are tried: each one far from the one before it.
STRIDE = 5
SPREAD = tuple(PALETTE[index * STRIDE % len(PALETTE)] for index in range(len(PALETTE)))
# Weight of a color on a control next to the new rows; a use anywhere in the map weighs 1.
ADJACENT = 3
STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def neighbors(controls: list[Control], names: set[str]) -> set[str]:
    """The controls one step from one of `names` in the layout of the profile (same row or same column)."""
    spots = {(control.row, control.column) for control in controls if control.name in names}
    return {control.name for control in controls if control.name not in names
            and any((control.row + down, control.column + right) in spots for down, right in STEPS)}


def fresh(rows: list[Row], controls: list[Control], taken: Iterable[str], page: int) -> str:
    """The color for new rows on the controls `taken` of `page`: the one with the lowest weight, 1 for each row of
    `rows` that has it and `ADJACENT` more for each one on a control next to `taken`. Equal weights: the first of
    `SPREAD`."""
    used = Counter(row.color for row in rows)
    close = neighbors(controls, set(taken))
    near = Counter(row.color for row in onPage(rows, page) if row.control in close)
    return min(SPREAD, key=lambda color: used[color] + ADJACENT * near[color])


def tinted(rows: list[Row], picked: list[Row], controls: list[Control], page: int) -> list[Row]:
    """`rows` with one color for the rows of `picked` that have none: the color one of them has, or else the
    freshest for their controls on `page`."""
    held = next((row.color for row in picked if row.color), None)
    others = [row for row in rows if row not in picked]
    color = held or fresh(others, controls, {row.control for row in picked}, page)
    return [row._replace(color=color) if row in picked and not row.color else row for row in rows]


def loosened(rows: list[Row], picked: list[Row], controls: list[Control], page: int) -> list[Row]:
    """`rows` with the rows of `picked` that are in a group in none, each with a color of its own: the freshest for
    its control on `page`, one row after the other in profile order. The first row of a group that ends keeps the
    color of the group."""
    order = {control.name: index for index, control in enumerate(controls)}
    leaving = sorted((row for row in picked if row.group), key=lambda row: order.get(row.control, len(order)))
    held = {row.group for row in rows if row not in leaving}
    for row in leaving:
        index = rows.index(row)
        others = rows[:index] + rows[index + 1:]
        color = fresh(others, controls, {row.control}, page) if row.group in held else row.color
        held.add(row.group)
        rows = [*rows[:index], row._replace(group=None, color=color), *rows[index + 1:]]
    return rows
