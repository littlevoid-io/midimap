"""Pages and layers: which rows are live on a page, and their bindings."""
from __future__ import annotations

from littlelib.midi.surface.surface_params import Binding, Param, action, resolve
from littlelib.midi.surface.surface_rows import Row, isAction


def pageCount(rows: list[Row]) -> int:
    """The highest page a row names; 1 without paged rows."""
    return max([row.page for row in rows if row.page is not None], default=1)


def onPage(rows: list[Row], page: int) -> list[Row]:
    """Rows of `page`, and the rows without a page whose control has no row of its own on `page`."""
    paged = {row.control for row in rows if row.page == page}
    return [row for row in rows if row.page == page or (row.page is None and row.control not in paged)]


def layered(manual: list[Row], auto: list[Row], page: int) -> list[tuple[Row, bool]]:
    """Live rows of `page` as (row, auto): the manual rows, then the auto rows whose control and target no manual row
    of the page uses."""
    live = onPage(manual, page)
    controls = {row.control for row in live}
    targets = {row.target for row in live}
    free = [row for row in onPage(auto, page) if row.control not in controls and row.target not in targets]
    return [(row, False) for row in live] + [(row, True) for row in free]


def bindings(manual: list[Row], auto: list[Row], page: int, params: dict[str, Param]) -> list[Binding]:
    """Bindings of `page`. Parameter rows whose target is not in `params` are left out (see `missing`)."""
    live = layered(manual, auto, page)
    return [_binding(row, isAuto, params) for row, isAuto in live if isAction(row.target) or row.target in params]


def missing(rows: list[Row], params: dict[str, Param]) -> list[str]:
    """Parameter targets of `rows` that `params` does not hold, in row order."""
    targets = [row.target for row in rows if not isAction(row.target) and row.target not in params]
    return list(dict.fromkeys(targets))


def _binding(row: Row, isAuto: bool, params: dict[str, Param]) -> Binding:
    return action(row) if isAction(row.target) else resolve(row, params[row.target], isAuto)
