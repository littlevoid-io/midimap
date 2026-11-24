"""Pages and layers: which rows are live on a page, and their bindings."""
from __future__ import annotations

from littlelib.midi.mapper.core.actions import isAction
from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.params import Binding, Param, action, resolve
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.rows import Row, pinned


def pageCount(rows: list[Row]) -> int:
    """The highest page a row names; 1 without paged rows."""
    return max([row.page for row in rows if row.page is not None], default=1)


def shownAfterRemoval(shown: int, removed: int) -> int:
    """The page to show once page `removed` is gone while `shown` was shown: the same page, which moves one back when
    it came after `removed`; the page before `removed` (at least 1) when it was the one shown."""
    return max(shown - 1, 1) if removed <= shown else shown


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


def composed(rows: list[Row], groups: list[Group], page: int, layer: int = 1) -> list[tuple[Row, bool]]:
    """Live rows of `page` on `layer` as (row, auto): per control the live rows `layer` has on `page`, else the live
    rows of layer 1, the base (`layered`; the auto group is on the base). Each row keeps its layer."""
    base = layered([row for row in rows if row.layer == 1], groups, page)
    if layer == 1:
        return base
    over = [(row, False) for row in onPage([row for row in rows if row.layer == layer], page)]
    covered = {row.control for row, _ in over}
    return [item for item in base if item[0].control not in covered] + over


def pageNote(rows: list[Row], groups: list[Group], page: int, layer: int = 1) -> str:
    """What a device shows about `page` next to its number: `Draft` on the page after the last one (it is gone once
    it is left without a binding), `Empty` on a page without a parameter binding on `layer`, else nothing."""
    if page > pageCount(rows + [row for group in groups for row in group.rows]):
        return "Draft"
    return "" if any(not isAction(row.target) for row, _ in composed(rows, groups, page, layer)) else "Empty"


def shown(manual: list[Row], group: Group) -> list[Row]:
    """Rows of `group` that no manual row hides, named by the group, page by page."""
    pages = dict.fromkeys(row.page or group.page for row in group.rows)
    return [row for page in pages for row, auto in layered(manual, [group], page) if auto]


def bindings(rows: list[Row], groups: list[Group], page: int, params: dict[str, Param], controls: list[Control],
             layer: int = 1) -> list[Binding]:
    """Bindings of `page` on `layer` (`composed`). Rows that bind nothing (`binds`) are left out (see `missing`)."""
    live, moving = composed(rows, groups, page, layer), _moving(controls)
    return [_binding(row, auto, params) for row, auto in live if binds(row, params, moving)]


def missing(rows: list[Row], params: dict[str, Param], controls: list[Control]) -> list[str]:
    """Targets of `rows` that bind nothing (`binds`), in row order."""
    moving = _moving(controls)
    return list(dict.fromkeys(row.target for row in rows if not binds(row, params, moving)))


def binds(row: Row, params: dict[str, Param], moving: set[str]) -> bool:
    """True when `row` binds: a parameter target of `params`, or an action on a control that is not in `moving` (the
    encoders and faders). An action runs on a press of a button only."""
    return row.control not in moving if isAction(row.target) else row.target in params


def _moving(controls: list[Control]) -> set[str]:
    """The names of the controls that send positions: every kind but `button`."""
    return {control.name for control in controls if control.kind != "button"}


def _binding(row: Row, auto: bool, params: dict[str, Param]) -> Binding:
    return action(row) if isAction(row.target) else resolve(row, params[row.target], auto)
