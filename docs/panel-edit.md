# Panel edit tools

Tab bar, control tab, curve indicator, keys and drags of the panel in `edit`. Edit rules: [mapping.md](mapping.md).

## Tab bar

- A tab bar sits above the top left cell of an island: selected cells whose plates share an edge.
- Which island (`carrier`, `src/islands.ts`): the one holding a selected cell; with several, the top left one.
- Other islands get a plain plate without a tab.
- Buttons are icons; the name shows on hover. Edit buttons preview their edit under the pointer.
- Which actions show: `toolsOf` (`src/tools.ts`), only those that change something on the layer shown.
- Group part: name, sort, color, remove. Drag the name onto a control: the group moves.
- Rename a group: click its name, type, Enter; Escape keeps it. Another group's name joins both.
- Sort shows only when it would change the group; never on a pinned group.
- Sort: non-buttons from the group's first encoder or fader, toggles and pulses from its first button.
- Selection part: name (`3 bindings`), group, ungroup, color, curve, pin, clear.
- Binding or selection name: drag it onto a control, as a drag of the cells; not when pinned.
- Color sets the `color` of every row; `Default color` empties it.
- Pin: binding, selection, group; hover marks the bindings it would move ([pins](pages.md#pins)).
- Curve: a popover of `core/easing` curves that rise 0 to 1 without turning back.
- Curve picker: families across; In, Out, InOut, OutIn down; Linear below.
- `Restore default`: binds selected controls to their profile default; shown while one is not at it.
- Restore ignores label, color and group; pinned controls stay and count as at default.
- `Reset to preset` (binding, selection, group): shown while a control has `changed`; values only.
- Clear removes the live rows of the control on the page shown and its auto row.
- `Open parameters`, last after a divider: the parameter dialog of each driven operator.
- The selected group has a dashed outline with travelling dashes (`src/outline.ts`).

## Control tab

- One selected bound control has a control tab (`ControlPart`): its actions only.
- In a group: right of the group tab (`ControlTab`); left where it would pass the right edge.
- Outside a group: the tab of the plate is the control tab.
- Title: the control name (`k2`), not the parameter label; it drags the binding.
- Outside a group: color, pin. In a group the group holds them.
- Both: curve (narrow cell only), reset, restore, clear, then `Open parameters`.
- Look: neutral glass, 1 px outline, as tall as the group tab (`ControlOutline`, `plate.ts`).

## Curve indicator

One control of a group selected, its curve picker open from the control tab:

![The curve picker](screenshots/curve.png)

- `CurveIndicator` draws the curve with `curvePath`, the function of the value math.
- Not linear: accent color. Linear: muted. Unbound controls, buttons and actions: none.
- A click opens the curve picker (`CurveMenu`); a pick sets the curve of that control.
- `perform` and auto rows: it shows, takes no press.
- In the cell from `CURVE_CELL` (112 px) wide (`curveInCell`), else on the control tab.
- In the cell: bottom right corner, 22 px; a small encoder puts it left of its ring.
- A layer over the cell (`CellCurve`) that takes no pointer: presses beside it and drops reach the cell.
- The click does not select the control. Coarse pointer: the hit area grows to 34 px.

## Keys

- Delete or Backspace clears the bindings of the selected controls.
- Ctrl+C, Ctrl+X, Ctrl+V (Cmd on macOS): copy, cut, paste ([mapping](mapping.md#copy-and-paste)).
- No key acts while a text field has focus.
- TouchDesigner: `keyboardin` of `panel` passes keys while the panel has focus ([panel-host](panel-host.md#input)).

## Drags

- Drag a bound control onto another: its binding moves, by replace or insert.
- Map rows and auto rows both move; a row without a page moves on every page ([pages](pages.md#pages)).
- Drag a selection: its bindings move to that control and the next of its kind.
- A selection moves onto the kind of its target control: mixed kinds land on one kind.
- Bindings beyond the last control of that kind stay where they are.
- A drag forward leaves the source control empty: no list reorder closes the gap.
- The binding or selection name starts the same drag (`DragName`); it reaches cells whose press drives.
- An insert shows a bar on the left of the control.
- A point in a grid gap counts for the control right of it or below it.
- During a drag, controls the drop would change get a dashed outline in their new color.
- Controls that would lose their binding are dimmed.
- The preview is a planned edit from the host, not applied.
- After a drop the marks stay until the new bindings arrive (at most 0.6 s).
- An operator with a group over the panel: the footer says its group moves.
