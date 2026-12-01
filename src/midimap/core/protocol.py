"""Messages between the map UI (the page) and its host, as typed dicts. `spec/protocol.json` holds the same shapes as
a JSON Schema: each class here is the entry of `$defs` with its name, and the tests compare the two."""
from __future__ import annotations

from typing import Literal, TypedDict

# The mode of midimap: the map is edited, or a cell drives its control.
Mode = Literal["edit", "perform"]


class ControlState(TypedDict):
    """A row of the profile with its first binding on the page shown; unbound or of a fixed kind (`display`, `fixed`, `space`):
    empty cells. Layout: `width` x `height` grid cells from `row`, `column`; rows with the same `join` form one body;
    `legend` and `icon` (a name of `web/src/icons.ts`) are printed on the device; `size`: its width in px where it is narrower than
    its cells (0: its cells). `pinned`: that binding is pinned. `curve`: its mapping curve, a name of `core/easing`
    (empty: unbound or an action). `layer`: the layer of that binding, from 1 (1: the base layer; 0: a Shift binding,
    live while Shift Layer is held; on another layer shown, a base binding or a Shift binding falls through). Light: `type`
    (`float`, `int`, `menu`, `toggle`, `momentary`, `pulse`, `action`), `steps` of an `int` or a `menu` (else 0) with
    `index`, the step of the value (a `toggle`, `momentary` or `pulse`: 1 while on, a pulse also while it flashes, else
    0), and `origin`, the position of zero of a `float` whose range crosses it. `physical`:
    where the control is at the device (0..1; a button: 1 pressed), bound or not; null until it moved or was set.
    `pickup`: the control writes only after soft takeover and is not yet where its parameter is. `changed`: the value
    of the first binding differs from the current preset (false without a current preset or a preset value).
    `warning`: why the last recall could not apply the value of the first binding, a short text such as `missing`
    (empty: none)."""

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
    curve: str
    layer: int
    type: str
    steps: int
    index: int | None
    origin: float | None
    physical: float | None
    pickup: bool
    changed: bool
    warning: str


class Snapshot(TypedDict):
    """The page shown, with values. Sent whenever one of them changes. `device`: the name of the device. `mode`: the
    mode of midimap, the same on every page: `edit` (the map is edited) or `perform` (a cell drives its control).
    `editDrive`: in `edit` the hit areas of bound cells (LED, track, arc) drive their controls too. `positions`: bound
    encoders and faders show where their control is at the device and the travel left until pickup. `exposed`: other
    machines reach the page without a key (TouchDesigner: `Panelnetworkaccess` on, `Panelkeyrequired` off); the page
    warns. `draft`: the page shown is the empty page after the last one, gone once it is left without a binding (pinned rows do not count).
    `presets`: the names of the named presets in the preset folder, sorted. `preset`: the name of the current preset
    (empty: the live state). `differs`: a value or the map rows differ from the current preset (false in the live state
    and while change marks are off). `status`: the status of the device. `note`: the last thing to tell about presets,
    such as targets a recall skipped (empty: none). `layer`: the layer shown, on the device too, from 1 (1: the
    base layer): the layer of the active hold (Shift Layer: the one above the current layer), else the current layer
    (`Layer`). `layers`: the number of layers, the highest layer a row is on. `actions`: the actions a button can take,
    for its menu: the built-in ones (sources `Pages`, `Layers`, `Presets`), then the flagged actions of the sources
    (a panel's own functions), in their order. `shifts`: the Shift action of a button by control, the target of its
    row on every page of the Shift layer (left out: none)."""

    type: Literal["state"]
    controls: list[ControlState]
    page: int
    pages: int
    selected: list[str]
    status: str
    device: str
    mode: Mode
    editDrive: bool
    positions: bool
    exposed: bool
    draft: bool
    presets: list[str]
    preset: str
    differs: bool
    note: str
    layer: int
    layers: int
    actions: list[Assignable]
    shifts: dict[str, str]


class Assignable(TypedDict):
    """An action a button can take: its target (an action, or a flagged pulse `<owner>:<name>`), its label, and its
    source: `Pages`, `Layers`, `Presets`, or the label of the source of a flagged pulse."""

    target: str
    label: str
    source: str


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
    """Every page of the map, without values. Sent when the map is bound. `unsorted`: the groups (of the map, the
    auto group) that a `sort` would change. `restorable`: the controls that a `restore` would change: they have a
    default binding (profile), are not at it and not pinned. `unpinnable`: the groups of the map whose pin does
    not fit."""

    type: Literal["bindings"]
    bindings: list[Bound]
    unsorted: list[Target]
    restorable: list[str]
    unpinnable: list[Target]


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
    that has a group moves the group, a drop on a pinned control does nothing, a pin does not fit); empty: none.
    `refused`: the edit changes nothing and `note` says why."""

    type: Literal["changes"]
    id: int
    changes: list[Change]
    note: str
    refused: bool


class Keys(TypedDict):
    """The keys held over the panel of the host, which passes none to the page: they count as held with the pointer
    events of the page."""

    type: Literal["keys"]
    ctrl: bool
    shift: bool


class Pointer(TypedDict):
    """The cursor of the panel of the host moved while its left button is held in `perform`: (u, v) from the bottom
    left of the page, beyond 0..1 outside it. The host passes these moves as no mouse event: the page moves a drag of
    a control by them."""

    type: Literal["pointer"]
    u: float
    v: float


class Welcome(TypedDict):
    """The first message to a page that connected, before `bindings` and `state`: the version of the messages the
    host speaks (`protocolVersion` of `spec/protocol.json`). A page built for another version shows an error and
    applies no other message."""

    type: Literal["welcome"]
    protocolVersion: int


class Building(TypedDict):
    """The page is being built again (`Rebuildpanel`): `running` until the build ends; a build that worked loads the
    page again."""

    type: Literal["building"]
    running: bool


ToPage = Welcome | Snapshot | Bindings | Hover | Leave | Locate | Changes | Keys | Pointer | Building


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
    (`name`: its key, not read), the page `name` (its number), or the preset `name` (empty: the live state; `reset`,
    `save`, `update`: the current preset)."""

    kind: Literal["control", "selection", "group", "auto", "page", "preset"]
    name: str


class Act(TypedDict):
    """An action on `target`. `move`: to `control`; the binding of a control with `insert` moves the bindings from
    there on down, the bindings of a selection fill `control` and the controls after it; a page with rows takes the
    place `page` (its new number), the pages between move one toward the place it left, and the page shown stays
    shown under its new number. `remove`: bindings are cleared, a group loses its rows, the auto group ends, a page,
    any page, loses its rows and the pages after it move one back (the page shown stays; the page before it when it
    was shown). `sort`:
    a group is laid out again in parameter order from its first control. `keep`: the auto group is saved to the map.
    `group`: the bindings of a selection become a new group; bindings of one group with bindings of none: those join
    the group, in its color. `ungroup`: the rows of a group, or of a selection, are
    in no group. `restore`: a control, or each selected control, that has a default binding (profile) is bound to it
    on every page in place of its rows; pinned ones stay. `recall`: the map rows of a preset, then its values; it
    becomes the current preset. `reset`: a recall of the current preset; on a control, a selection or a group: the
    values of their targets go back to those of the current preset. A preset: `add` copies its files under the next free
    number of its name (`intro 02`, `take10`), the current preset stays; of the live state it saves the map and the
    values as a new preset, the first free `preset01`, `preset02`, ..., which becomes current; `save` writes the map
    and the values into the current preset; `remove` deletes its files (undo brings them back), and the current one
    returns to the live state, recalled. `copy`: the host keeps the live bindings of a control or of the selection on
    the page shown and the values of their targets, across recalls; not an edit. `paste`: those bindings on the page shown, from the control
    `name` or the first selected control (keeping their places within a kind), or without one onto the controls they
    were copied from; the rows there are replaced, pinned controls skipped, the values written; one undo step. A
    target without the action: nothing happens."""

    type: Literal["act"]
    action: Literal["move", "remove", "sort", "keep", "group", "ungroup", "add", "restore", "recall", "reset", "save",
                    "copy", "paste"]
    target: Target
    control: str
    insert: bool
    page: int


class Properties(TypedDict, total=False):
    """Cells of map rows. `color`: `rrggbb`, empty for the default color. `group`: the new name of a group; only a
    group has it. `pin`: pinned on every page on their controls, or unpinned onto the page shown; the auto group
    has none. `curve`: the mapping curve of the parameter rows, a name of `core/easing` (`Linear.None`: the
    default). `name`: the new name of a preset, a file stem; only a preset has it. `action`: the action a button
    takes, one row on every page of the layer shown in place of its rows there (only a control has it; `Actions can
    only be assigned to buttons` for another kind); with `shift` on the Shift layer instead, where an empty `action` removes its row."""

    color: str
    group: str
    pin: bool
    curve: str
    name: str
    action: str
    shift: bool


class Update(TypedDict):
    """Sets `properties` on the rows of `target` in the map, or renames a preset (`name`). The auto group has none."""

    type: Literal["update"]
    target: Target
    properties: Properties


class Open(TypedDict):
    """Opens the parameter dialog of each operator the parameter rows of `target` drive, once per operator: the live
    rows of a control or of the selection on the page shown, the rows of a group of the map, the rows of the auto
    group. Actions, a page and targets that are not found open nothing. Not an edit."""

    type: Literal["open"]
    target: Target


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


class Drive(TypedDict):
    """A control input from the page, handled like device input through every binding of `control`; the page sends
    it in `perform`. `value`: a position 0..1; a button sends 1 on press, 0 on release."""

    type: Literal["drive"]
    control: str
    value: float


class Switch(TypedDict):
    """Sets the mode of midimap (`Mode`), for every page: `edit` or `perform`."""

    type: Literal["switch"]
    mode: Mode


class Layer(TypedDict):
    """Picks the current layer (`Layer` of midimap), which the panel and the device show and edit: from 1, up to one
    past `layers` (a new layer, kept once it gets a binding). Shown at once, also while a layer is held, until the
    next hold event."""

    type: Literal["layer"]
    layer: int


ToHost = Select | Turn | Act | Update | Hit | Preview | Open | Drive | Switch | Layer
