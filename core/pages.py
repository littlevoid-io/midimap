"""Pages and layers: which rows are live on a page, and their bindings."""
from __future__ import annotations

from littlelib.midi.surface.core.automap import Group
from littlelib.midi.surface.core.params import Binding, Param, action, resolve
from littlelib.midi.surface.core.rows import Row, isAction, pinned


def pageCount(rows: list[Row]) -> int:
    """The highest page a row names; 1 without paged rows."""
    return max([row.page for row in rows if row.page is not None], default=1)


def onPage(rows: list[Row], page: int) -> list[Row]:
    """Rows of `page`, and the rows without a page whose control has no row of its own on `page`. On a pinned
    control only its pinned rows."""
    pins = pinned(rows)
    paged = {row.control for row in rows if row.page == page}
    live = [row for row in rows if row.page == page or (row.page is None and row.control not in paged)]
    return [row for row in rows if row.pin or (row in live and row.control not in pins)]


def layered(manual: list[Row], groups: list[Group], page: int) -> list[tuple[Row, bool]]:
    """Live rows of `page` as (row, auto): the manual rows, then per group the auto rows whose control and target no
    row before them uses, named by their group (its key)."""
    live = [(row, False) for row in onPage(manual, page)]
    for group in groups:
        controls = {row.control for row, _ in live}
        targets = {row.target for row, _ in live}
        free = [row for row in group.rows if row.page == page and row.control not in controls and row.target not in targets]
        live += [(row._replace(group=group.key), True) for row in free]
    return live


def pageNote(manual: list[Row], groups: list[Group], page: int) -> str:
    """What a device shows about `page` next to its number: `Draft` on the page after the last one (it is gone once
    it is left without a binding), `Empty` on a page without a parameter binding, else nothing."""
    if page > pageCount(manual + [row for group in groups for row in group.rows]):
        return "Draft"
    return "" if any(not isAction(row.target) for row, _ in layered(manual, groups, page)) else "Empty"


def shown(manual: list[Row], group: Group) -> list[Row]:
    """Rows of `group` that no manual row hides, named by the group, page by page."""
    pages = dict.fromkeys(row.page or group.page for row in group.rows)
    return [row for page in pages for row, auto in layered(manual, [group], page) if auto]


def bindings(manual: list[Row], groups: list[Group], page: int, params: dict[str, Param]) -> list[Binding]:
    """Bindings of `page`. Parameter rows whose target is not in `params` are left out (see `missing`)."""
    live = layered(manual, groups, page)
    return [_binding(row, auto, params) for row, auto in live if isAction(row.target) or row.target in params]


def missing(rows: list[Row], params: dict[str, Param]) -> list[str]:
    """Parameter targets of `rows` that `params` does not hold, in row order."""
    targets = [row.target for row in rows if not isAction(row.target) and row.target not in params]
    return list(dict.fromkeys(targets))


def _binding(row: Row, auto: bool, params: dict[str, Param]) -> Binding:
    return action(row) if isAction(row.target) else resolve(row, params[row.target], auto)
