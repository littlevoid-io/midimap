"""Pages and layers: which rows are live on a page, and their bindings."""
from __future__ import annotations

from littlelib.midi.surface.surface_automap import Group
from littlelib.midi.surface.surface_params import Binding, Param, action, resolve
from littlelib.midi.surface.surface_rows import Row, isAction


def pageCount(rows: list[Row]) -> int:
    """The highest page a row names; 1 without paged rows."""
    return max([row.page for row in rows if row.page is not None], default=1)


def onPage(rows: list[Row], page: int) -> list[Row]:
    """Rows of `page`, and the rows without a page whose control has no row of its own on `page`."""
    paged = {row.control for row in rows if row.page == page}
    return [row for row in rows if row.page == page or (row.page is None and row.control not in paged)]


def layered(manual: list[Row], groups: list[Group], page: int) -> list[tuple[Row, str]]:
    """Live rows of `page` as (row, group key): the manual rows (key ``), then per group the auto rows whose control
    and target no row before them uses."""
    live = [(row, "") for row in onPage(manual, page)]
    for group in groups:
        controls = {row.control for row, _ in live}
        targets = {row.target for row, _ in live}
        free = [row for row in group.rows if row.page == page and row.control not in controls and row.target not in targets]
        live += [(row, group.key) for row in free]
    return live


def shown(manual: list[Row], group: Group) -> list[Row]:
    """Rows of `group` that no manual row hides."""
    return [row for row in group.rows if (row, group.key) in layered(manual, [group], row.page or group.page)]


def bindings(manual: list[Row], groups: list[Group], page: int, params: dict[str, Param]) -> list[Binding]:
    """Bindings of `page`. Parameter rows whose target is not in `params` are left out (see `missing`)."""
    live = layered(manual, groups, page)
    return [_binding(row, key, params) for row, key in live if isAction(row.target) or row.target in params]


def missing(rows: list[Row], params: dict[str, Param]) -> list[str]:
    """Parameter targets of `rows` that `params` does not hold, in row order."""
    targets = [row.target for row in rows if not isAction(row.target) and row.target not in params]
    return list(dict.fromkeys(targets))


def _binding(row: Row, group: str, params: dict[str, Param]) -> Binding:
    return action(row) if isAction(row.target) else resolve(row, params[row.target], group)
