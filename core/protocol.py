"""Messages between the map UI (the page) and its host, as typed dicts. `spec/protocol.json` holds the same shapes as
a JSON Schema: each class here is the entry of `$defs` with its name, and the tests compare the two."""
from __future__ import annotations

from typing import Literal, TypedDict


class ControlState(TypedDict):
    """A row of the profile with its first binding on the page shown; unbound or of a fixed kind (`display`, `fixed`, `space`):
    empty cells. Layout: `width` x `height` grid cells from `row`, `column`; rows with the same `join` form one body;
    `legend` and `icon` (a Lucide name) are printed on the device; `size`: its width in px where it is narrower than
    its cells (0: its cells). `pinned`: that binding is pinned. Light: `type`
    (`float`, `int`, `menu`, `toggle`, `momentary`, `pulse`, `action`), `steps` of an `int` or a `menu` (else 0) with
    `index`, the step of the value, and `origin`, the position of zero of a `float` whose range crosses it."""

    control: str
    kind: str
    row: int
    column: int
    width: int
    height: int
    join: str
    legend: str
    icon: str
    size: int
    target: str
    label: str
    text: str
    position: float | None
    color: str | None
    group: str
    auto: bool
    pinned: bool
    type: str
    steps: int
    index: int | None
    origin: float | None


class Snapshot(TypedDict):
    """The page shown, with values. Sent whenever one of them changes."""

    type: Literal["state"]
    controls: list[ControlState]
    page: int
    pages: int
    selected: list[str]
    status: str


class Bound(TypedDict):
    """The first binding of a control on a page."""

    page: int
    control: str
    target: str
    label: str
    color: str
    group: str
    auto: bool


class Bindings(TypedDict):
    """Every page of the map, without values. Sent when the map is bound."""

    type: Literal["bindings"]
    bindings: list[Bound]


class Hover(TypedDict):
    """Items of the host are dragged over the point (u, v) of the page, from its bottom left. `insert`: a drop on
    the left edge of a control inserts."""

    type: Literal["hover"]
    u: float
    v: float
    insert: bool


class Leave(TypedDict):
    """The drag of `Hover` left the page."""

    type: Literal["leave"]


class Locate(TypedDict):
    """Items were dropped at (u, v): the page answers with `Hit`."""

    type: Literal["locate"]
    id: int
    u: float
    v: float


class Change(TypedDict):
    """What an edit does to a control. It gets the binding of `target`: `added`, `moved` there from another control,
    or `replaced` (the binding it had leaves the page). Or its binding is `removed`."""

    control: str
    kind: Literal["added", "moved", "replaced", "removed"]
    target: str
    color: str
    auto: bool


class Changes(TypedDict):
    """The answer to `Preview`, on the page shown. `note`: a line about the edit for the user (a drop of an operator
    that has a group moves the group, a drop on a pinned control does nothing, a pin does not fit); empty: none."""

    type: Literal["changes"]
    id: int
    changes: list[Change]
    note: str


class Keys(TypedDict):
    """The keys held over the panel of the host, which passes none to the page: they count as held with the pointer
    events of the page."""

    type: Literal["keys"]
    ctrl: bool
    shift: bool


ToPage = Snapshot | Bindings | Hover | Leave | Locate | Changes | Keys


class Select(TypedDict):
    """The controls selected on the map, in place of those before."""

    type: Literal["select"]
    controls: list[str]


class Turn(TypedDict):
    """`step` pages forward (negative: back)."""

    type: Literal["page"]
    step: int


class Target(TypedDict):
    """What an action or a property applies to: the binding of the control `name`, the bindings of the selected
    controls (`name` is not read: the host holds the selection), the group `name` of the map, the auto group
    (`name`: its key, not read), or the page `name` (its number)."""

    kind: Literal["control", "selection", "group", "auto", "page"]
    name: str


class Act(TypedDict):
    """An action on `target`. `move`: to `control`; the binding of a control with `insert` moves the bindings from
    there on down, the bindings of a selection fill `control` and the controls after it. `remove`: bindings are
    cleared, a group loses its rows, the auto group ends, a page loses its rows and the pages after it move one back
    (the page before it is shown). `add`: an empty page after a page, shown; the pages after it move one on. `sort`:
    a group is laid out again in parameter order from its first control. `keep`: the auto group is saved to the map.
    `group`: the bindings of a selection become a new group. `ungroup`: the rows of a group, or of a selection, are
    in no group. A target without the action: nothing happens."""

    type: Literal["act"]
    action: Literal["move", "remove", "sort", "keep", "group", "ungroup", "add"]
    target: Target
    control: str
    insert: bool


class Properties(TypedDict, total=False):
    """Cells of map rows. `color`: `rrggbb`, empty for the default color. `group`: the new name of a group; only a
    group has it. `pin`: pinned on every page on their controls, or unpinned onto the page shown; the auto group
    has none."""

    color: str
    group: str
    pin: bool


class Update(TypedDict):
    """Sets `properties` on the rows of `target` in the map. The auto group has none."""

    type: Literal["update"]
    target: Target
    properties: Properties


class Drop(TypedDict):
    """The items of `Hover`, dropped on `control`. Only inside `Preview`."""

    type: Literal["drop"]
    control: str
    insert: bool


class Hit(TypedDict):
    """The answer to `Locate`: the control at its point (empty: none)."""

    type: Literal["hit"]
    id: int
    control: str
    insert: bool


Edit = Act | Update | Drop


class Preview(TypedDict):
    """Asks what `edit` would change; nothing is applied."""

    type: Literal["preview"]
    id: int
    edit: Edit


ToHost = Select | Turn | Act | Update | Hit | Preview
