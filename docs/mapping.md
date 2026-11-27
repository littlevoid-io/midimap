# Mapping

Rules of drops, colors, groups, the auto group (Follow), copy and paste, and undo. Pages and pins: [pages.md](pages.md). Panel tools: [panel-edit.md](panel-edit.md). Button actions: [actions.md](actions.md).

## Drops

- A parameter dropped on a control binds on the current page, replacing what is there.
- The pars of a par group (`Tint` r, g, b) fill that control and the next of its kind.
- Left quarter of a control, or the gap before it: insert; bindings shift to the next free control.
- An operator dropped on a control writes its enabled, writable, constant custom pars from there, as a group.
- Dropped off a control, the layout starts at the first one.
- Layout: toggles, pulses on buttons; the rest on encoders, then faders; bound controls skipped.
- Pars without a control on the page go to the pages after.
- `Builtinpars` on: built-in pars too, after custom ones, without the common pages (`Common`; COMPs also `Extensions`).
- A dropped par with a row on the page keeps its group and color: the row moves.
- An `Actions` par of the midimap COMP binds its action ([actions](actions.md#page-actions)); on an encoder or fader nothing.
- A pinned control refuses every drop: footer `Pinned: unpin to change`.
- A dragged par arrives as `ParGroup` or `Par`; both bind the same.
- Mode `Perform`: every drop is refused, footer `Perform: switch to Edit to map`.
- A refused drop changes nothing and shows no insert bar ([protocol](protocol.md#to-the-page)).
- A new row carries the current page; it replaces rows of that page on its control or target; rows without a page stay covered.

## Colors

- A dropped par or operator gets the palette color of lowest weight.
- Weight: 1 per map row with that color, 3 more per row on a neighbor control.
- Ties: colors tried in an order that keeps each far from the one before.
- Pars of one drop share a color; a group with a color keeps it.
- A saved auto group gets a color. Palette: `spec/palette.json` (`PALETTE` of `core/spec.py`).

## Groups

The group `noise` selected: plate and tab bar ([panel tools](panel-edit.md#tab-bar)):

![A group selected](screenshots/group.png)

- A group: rows with the same `group` cell.
- A dropped operator names its group by owner path (`geo1/noise1`); renames are followed.
- Existing rows of its pars move into the group, keeping curve, range, label, color.
- The group is laid out in the order of the operator's pars.
- Dropping the operator again lays the group out from the new control.
- A group move or drop pulls every row of the group's targets into it.
- A group is an operator's group while all rows target it and it carries its owner path.
- A par the operator gets later joins its group: next free control after its last row.
- A join takes the group color, is an undo step, and needs the poll.
- A par cleared from the group stays out; a change of `Builtinpars` adds none.
- A par that is only enabled (a mode shows it) is not new.
- Ungroup: rows stay, each with a color of its own; the first keeps the group color.
- Several groups' rows sort by owner path, then by each parameter dialog.
- Several operators dropped at once: one group each, in drop order, from the control hit on.
- Each group skips the controls the groups before took; what finds no control goes to the pages after.
- `Remove` on a group deletes its rows, also those the map had before the operator was dropped.
- A new group from a selection gets one color; its name is `group<n>` until renamed.
- A sort or move of a group made from a selection needs the pars of its rows.
- Sort and a group move give rows without a page the page shown.
- Sort starts at the first control the group has on its earliest page; a group spanning pages is laid out from there.
- A row that moves into a group keeps its color.
- A color set on a control with only an auto row does nothing; the bar offers no color there.
- A page with its own row for a target leaves an every-page row of it on another control live: both drive it.
- Pars added while the extension was not running do not join their group.

## Auto group

The auto group of a followed operator, selected: blue, dashed edge.

![The auto group](screenshots/follow.png)

- `Followselection` auto-maps the current operator of the network editor: the auto group.
- Then the operators nested in it (`Owners.nested`): none in TouchDesigner; the folders below a folder in the browser.
- Start: the selected control on the page shown, or the next free; no selection: where it started before.
- The next selection replaces it; operators without usable pars, the midimap COMP and its content are skipped.
- Memory only: gone with the project or an extension reload. Blue with a dashed edge.
- Tab bar: sort, `Save to map` (rows become a map group), remove; no color, no pin.
- With `Followselection` on, a removed auto group returns while its operator is current.
- A map row wins over an auto row on its page, by control and target; the auto row hides.
- Clear on an auto control removes that binding for good; the other auto rows stay.
- An added par gets the next free control after the last row; a removed par frees its control.
- Found by the poll, 4 times a second, about 0.1 ms: TouchDesigner has no event.
- Layout: switches on buttons; the rest on encoders, then faders; controls with feedback only, profile order.
- `Followclosegaps` on: the auto group is laid out again when a mode shows or hides pars, or a control is cleared or taken.

## Copy and paste

- Ctrl+C (Cmd+C) copies the live rows of the selected controls on the page shown.
- Copied: every cell of a row (group, color, range, curve, label, pin) and the values of its targets.
- Values: as a preset holds them (`capture`); an auto row is copied without its group.
- The clipboard is the host's, in memory: one for every page, kept across recalls.
- A copy of controls without a binding keeps the clipboard before. Gone with an extension reload.
- Ctrl+X (Cmd+X) cuts: a copy, then a clear of the selected controls (the clear is one undo step). Not in `Perform`.
- Ctrl+V (Cmd+V) pastes on the page shown, one undo step: rows and values, as a recall.
- With a selection: from its first control in profile order.
- From there the copied controls keep their places within a kind; the kinds follow one another.
- They land on the kind of that control, as a move of a selection; beyond the last control: left out.
- Without a selection: onto the controls they were copied from.
- The rows of the page shown on those controls are replaced; rows without a page stay covered.
- Auto rows there are cleared. Pinned controls are skipped; a paste from a pinned control does nothing.
- A copied pin is pinned again; rows in its way move ([pins](pages.md#pins)).
- The values of the rows that land are written; undo writes the values before.
- Refused with a footer note: in `Perform`, before any copy, a pin that does not fit.
- Layout rule: `core/clipboard.py` (`landing`); cases in `spec/vectors/paste.json`.

## Undo

- Every edit is a step of the host's undo stack: TouchDesigner's (Ctrl+Z, Ctrl+Y), or `MemoryHistory` in the browser.
- A step brings back the map rows and the auto group; page edits also the page.
- Steps from before an extension reload do nothing.
- In TouchDesigner the steps sit between its other steps (par edits, MCP calls); Ctrl+Z undoes the top one.
- A par that joins a group is a step of its own; an undo removes it for good.
- An undo of a page edit shows the page from before; any other undo leaves the page.
