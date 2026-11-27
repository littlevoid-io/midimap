# Mapping

Rules of drops, actions, groups, the auto group, pins, pages, copy and paste, and undo. Panel: [panel.md](panel.md).

## Drops

- A parameter dropped on a control binds on the current page, replacing what is there.
- The pars of a par group (`Tint` r, g, b) fill that control and the next of its kind.
- Left quarter of a control, or the gap before it: insert.
- Insert shifts the bindings from that control to the next free one; none free: nothing.
- An operator dropped on a control writes its custom pars from there, as a group.
- Custom pars taken: enabled, writable, constant mode.
- Dropped off a control, the layout starts at the first one.
- Layout: toggles, pulses on buttons; the rest on encoders, then faders; bound controls skipped.
- Pars without a control on the page go to the pages after.
- `Builtinpars` on: built-in pars too, after custom ones, without the family's common pages.
- Common pages: `Common`; COMPs also `Extensions`; SOPs none.
- A dropped par with a row on the page keeps its group and color: the row moves.
- An `Actions` par of the midimap COMP dropped on a button binds its action (`preset.next`), not the par.
- Header `Actionshead` of page `Actions` says so: `Drag onto a panel button to map`.
- So the map stays portable: an action target does not depend on where the midimap COMP sits.
- On an encoder or fader an action par binds nothing: footer `Actions can only be assigned to buttons`.
- A drop with an action par binds only the actions among its pars; other midimap pars bind nothing.
- The action row carries the current page, as any drop; pin it to keep it on every page.
- A pinned button refuses it: footer `Pinned: unpin to change`.
- A dragged par arrives as `ParGroup` or `Par`; both bind the same.
- midimap pars without an action: refused on hover and drop, footer `Only the Actions pars of midimap bind`.
- Mode `Perform`: every drop is refused, footer `Perform: switch to Edit to map`.
- Refusals (`drops.refusal`): a `changes` answer with `refused`; the drop's plan changes nothing.
- A refused drag of pars sends `hover` with `insert` false: no insert bar.
- A new row carries the current page; it replaces rows of that page on its control or target.
- Rows without a page stay; the page row covers them on its control.
- Every edit is written to `table_map`, and through it to the map file.

## Actions

- A button's menu (right click in `edit`) binds an action: `update` with `action` (`core/menu.py`).
- Sections: `Pages`, `Layers` (steps, Shift Layer, `Hold layer <n>`), `Presets`, then one per source.
- Sources: the flagged pulses (`Param.action`), `<owner>:<name>`, listed by `Owners.actions`.
- TouchDesigner: the pulses of the operators of `Actionowners` (page `Actions`); source: the operator name.
- A COMP lists its custom pulses; any other operator its built-in pulses too.
- Browser: `Adapter.actions`; source: the action's `group` (little-dialkit: `Versions`).
- A pick binds every page of the layer shown, in place of that control's rows there; one undo step.
- `With Shift`: the same on the Shift layer; its `Clear` removes the Shift row, disabled without one.
- `Clear`: `remove` of the binding of the layer shown.
- Heading `Actions` on top, on buttons only.
- Encoders and faders: one disabled item, `Actions can only be assigned to buttons`; a pinned button: `Pinned: unpin to change`.
- An item shows the action's label; its tooltip the action's name (`target` after the last `:`).
- The action of the button on the layer shown is checked, with its source.
- The Shift action (`state.shifts`) is checked in `With Shift`, with its source and `With Shift`.
- `state.shifts`: the target of the control's row on every page of the Shift layer.
- A flagged pulse dropped on an encoder or fader is refused: `Actions can only be assigned to buttons`.
- A flagged pulse on an encoder or fader in the map does not bind (`pages.binds`).
- A dropped operator lays its flagged pulses on buttons, as any pulse.
- Unflagged pulses keep the rule of encoders and faders: crossing 0.5 fires.
- A source gone: its rows stay and show as missing (`Unbound`).
- A pulse fired and a built-in action run flash their button (`FLASH`); a hold stays lit while held.

## Colors

- A dropped par or operator gets the palette color of lowest weight.
- Weight: 1 per map row with that color, 3 more per row on a neighbor control.
- Ties: colors tried in an order that keeps each far from the one before.
- Pars of one drop share a color; a group with a color keeps it.
- A saved auto group gets a color. Palette: `spec/palette.json` (`PALETTE` of `core/spec.py`).

## Groups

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

## Auto group

- `Followselection` auto-maps the current operator of the network editor: the auto group.
- Then the operators nested in it (`Owners.nested`): none in TouchDesigner; the folders below a folder in the browser.
- Start: the selected control (first in profile order) on the page shown, or the next free.
- No selection: where the auto group before started.
- The next selection replaces it; operators without usable pars, the midimap COMP and its content are skipped.
- Flagged pulses (`Param.action`) are left out: Follow maps content, not functions.
- Memory only: gone with the project or an extension reload.
- Blue with a dashed edge; `Followedoperator` names its operator.
- Tab bar: sort, `Save to map` (rows become a map group), remove; no color, no pin.
- With `Followselection` on, a removed auto group returns while its operator is current.
- A map row wins over an auto row on its page, by control and target; the auto row hides.
- Clear on an auto control removes that binding; the par gets no control again.
- Auto rows stay when another one is cleared, moved or hidden.
- An added par gets the next free control after the last row; a removed par frees its control.
- Found by the poll, 4 times a second, about 0.1 ms: TouchDesigner has no event.

## Pins

- Pinned rows keep their controls on every page; a pinned cell has a pin mark.
- Rows of other pages on those controls move to the next free control of their kind.
- No room on the page: to the next page with room, else a new page at the end.
- A group is not split: its rows of that page move together.
- A row without a page needs a control free on every page; none: `No remaining space left to pin`.
- A group spanning pages is laid out once, parameter order, from its first control.
- Refused when a kind has fewer free controls than the group has rows: `Too large to pin`.
- A refused edit: its note in the footer in `--color-warning`, while hovered and 6 s after; 6 s after a click.
- A group whose pin is refused has a muted pin button; a click shows the note again.
- Bindings and selections: no muted button; the note shows on hover only.
- Nothing lands on a pinned control: drops, moves, inserts, group moves, auto-map skip it.
- A drop on it does nothing: footer `Pinned: unpin to change`, cursor `not-allowed`.
- Pinned bindings and groups do not move or sort; clear, color, remove work.
- A par joining a pinned group is pinned, or stays out without a free control.
- Unpin: the rows get the page shown.

## Pages

- The page after the last one is empty, to fill by drop.
- The next-page button and `Page` reach it; the device's page buttons stay on pages with rows.
- Add (`+` after the page maps): shows the draft; new pages are made at the end only.
- Move (drag a page map): the page takes the new place; the pages between move one toward the gap.
- A move renumbers page rows and auto rows; rows without a page and pinned rows stay.
- A group spanning pages keeps each row on its page, under the new number.
- After a move the page shown stays shown, under its new number. One move is one undo step.
- The draft does not move. Presets keep their saved page order: a move marks the map as differing.
- Remove (`-` of a page map): deletes that page's rows, any page; later pages move back.
- After a remove the page shown stays, renumbered; removing the page shown shows the page before.
- Removed auto rows: their pars get no control again in the auto group.
- Rows without a page stay. Pages are moved and removed on the panel only.
- XL3 Shift: Shift Layer; with Shift, page buttons go to the first or last page, track buttons step the layer ([layers.md](layers.md#defaults)).
- The last page: the last one with rows, not the draft.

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
- A copied pin is pinned again; rows in its way move ([pins](#pins)).
- The values of the rows that land are written; undo writes the values before.
- Refused with a footer note: in `Perform`, before any copy, a pin that does not fit.
- Layout rule: `core/clipboard.py` (`landing`); cases in `spec/vectors/paste.json`.

## Undo

- Every edit is a step of the TouchDesigner undo stack (Ctrl+Z, Ctrl+Y).
- A step brings back the map rows and the auto group; page edits also the page.
- Steps from before an extension reload do nothing.
