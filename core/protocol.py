"""Messages between the map UI (the page) and its host, as typed dicts. `spec/protocol.json` holds the same shapes as
a JSON Schema: each class here is the entry of `$defs` with its name, and the tests compare the two."""
from __future__ import annotations

from typing import Literal, TypedDict


class ControlState(TypedDict):
    """A control of the profile with its first binding on the page shown; unbound: empty cells."""

    control: str
    kind: str
    row: int
    column: int
    target: str
    label: str
    text: str
    position: float | None
    color: str | None
    group: str
    auto: bool


class Snapshot(TypedDict):
    """The page shown, with values. Sent whenever one of them changes."""

    type: Literal["state"]
    controls: list[ControlState]
    page: int
    pages: int
    selected: str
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
    """The answer to `Preview`, on the page shown."""

    type: Literal["changes"]
    id: int
    changes: list[Change]


ToPage = Snapshot | Bindings | Hover | Leave | Locate | Changes


class Select(TypedDict):
    type: Literal["select"]
    control: str


class Turn(TypedDict):
    """`step` pages forward (negative: back)."""

    type: Literal["page"]
    step: int


class Clear(TypedDict):
    type: Literal["clear"]
    control: str


class Move(TypedDict):
    """The binding of `source` goes to `control`."""

    type: Literal["move"]
    source: str
    control: str
    insert: bool


class GroupAction(TypedDict):
    """An action on the group `key` (`auto`: the auto group): `move` to `control`, `keep` (save the auto group to the
    map) or `remove`."""

    type: Literal["group"]
    key: str
    auto: bool
    action: Literal["move", "keep", "remove"]
    control: str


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


Edit = Clear | Move | GroupAction | Drop


class Preview(TypedDict):
    """Asks what `edit` would change; nothing is applied."""

    type: Literal["preview"]
    id: int
    edit: Edit


ToHost = Select | Turn | Clear | Move | GroupAction | Hit | Preview
