# Screen map

The page in `view`: display, selection, tab bar and drags. Edit rules: [mapping.md](mapping.md).

## Display

- `view` draws the profile's controls with label, value, position and color of the current page.
- Laid out like the device: `width`, `height`, `join` of the profile.
- Open with `Open Map`, or any panel that shows `view`.
- The header names the device; the status shows with `?` or while not ready.
- The dot is green while the status is `ready`; the preset note follows the status when set.
- The header shows every page as a small map: a dot per control in its binding color.
- A click on a page map shows that page.
- `?` or the question mark button shows control names, the status and the footer help line.
- Header icons are `IconButton`s: `label` is the tooltip and `aria-label`.
- The header toggles the mode: icons `Edit mode` and `Perform mode`; a click sends `switch`, the host holds it.

## Tooltips

- Every icon button, page map, preset name and group name has a tooltip (`MapTooltip`).
- Opens after 400 ms of hover; a neighbour within 300 ms opens at once.
- Closes when the pointer leaves, on a press and on a click.
- A shortcut shows after the text: `?` for names, `Delete` for clear.
- None opens during a drag, the lasso or a drop from TouchDesigner.
- Focus opens one from the keyboard only; touch opens none.
- Checked in the Web Render TOP (2026-11-22): a hover through `interactMouse` opens one; leaving closes it.
- A changed value: an accent dot at the top right of its cell (`changed`).
- A recall warning (`warning`, e.g. `missing`) replaces the value line, in the warning tone; below a printed icon.

## Perform

- `Perform` hides selection, plate, tab bar, page add and remove; Delete and drags do nothing.
- A bound cell carries the gesture of its kind (`web/src/components/perform`); unbound cells do nothing.
- Fader: vertical drag from the press, relative to the host position; a tap sends nothing.
- Encoder: vertical and horizontal drag; up or right is more.
- Travel: the fader's track height, 200 px for an encoder; Shift x0.1, not on touch.
- A held drag goes on outside the panel; the release outside ends it.
- Wheel: one step per notch; Shift fine. Double click: reset to the preset value.
- Button: 1 on press, 0 on release, cancel or lost capture.
- Each gesture captures its pointer: two fingers drive two cells.

## Drive in Edit (experiment)

- With `editDrive` (par `Editdrive`), `Edit` drives from three hit areas: LED, fader track, encoder arc.
- Hit area: the shape grown by `PAD` px; the drive element covers the cell and tests the press point.
- A press it takes is marked `defaultPrevented`: the cell starts no drag and selects nothing.
- Any other press goes on to the cell: select, cell drag, rectangle as before.
- Rules and open items: [values.md](values.md#drive-in-edit-experiment-2026-11-22).

## Presets

- With `folder` on, the `display` cell shows the current preset, else `No preset`; the page number moves top right.
- An accent dot beside the name while `differs`; a click on the name renames it in place.
- `expand_more` opens the preset list; a pick recalls, the current one is checked.
- Buttons New, Save, Reset, Delete; disabled ones are dimmed. After New the name field opens.

## Lights

| Type | Light |
|---|---|
| float | Arc or bar; from the middle when the range crosses 0 |
| int | Segments; a float beyond the kind's limit |
| menu | One lit segment; a window follows the item, fading at a cut end |
| toggle | Solid or dim |
| pulse, momentary, action | Hollow |

- Segment limits: encoder 8, fader 16, button 5.
- A toggle, pulse or momentary on an encoder or fader is full when on.
- A bound encoder or fader has a mark at its origin and a track tinted in its color.
- A value change makes the light glow (1.8 s tail).
- A button with a profile `icon` draws its light as that icon, below the legend.
- Icon at rest: an outline for pulse, momentary, action. Unbound: the empty-track tone.
- A bound icon button shows its label above the icon; an action binding keeps its legend.
- The magnet button shows each bound fader's device position as a white line.
- A fader waiting for takeover has the travel left outlined.
- Fader positions survive map changes. An encoder the host sets (XL3) has no indicator.
- An unbound control that moves shows its position in a neutral tone; the glow fades in 1.8 s.

## Selection

- Click a control: selected; the footer shows label, value (mono, on a plate) and target.
- A press on empty space clears the selection.
- Rectangle from empty space or an unbound control: selects the bound controls it touches.
- Empty space: anywhere on the page, header, footer, grid gaps and margins included.
- No rectangle from buttons, fields, the tab bar or a bound cell (its press drags).
- One `pointerdown` listener on the page root starts it (`src/state/lasso.ts`).
- Rectangle with Ctrl adds, with Shift removes.
- Ctrl click toggles a control; Shift click selects rows and columns from the last click.
- `view` passes Ctrl and Shift of the panel to the page (`keys`).
- `Selected` of `view` holds the names, separated by spaces.
- Unbound controls do not count in a selection that holds a binding.
- Selected bindings that are a whole group on the page shown act as that group.
- The footer then names the group and its number of controls.

## Tab bar

- A tab bar sits above the selected cell, or the first cell of its group.
- Its buttons are icons; the name shows on hover.
- Group part: name, sort, color, remove. Drag the name onto a control: the group moves.
- Sort shows only when it would change the group; never on a pinned group.
- Sort: non-buttons from the group's first encoder or fader, toggles and pulses from its first button.
- Color sets the `color` of every row; `Default color` empties it.
- Binding part (outside a group): name, color, pin, clear.
- Selection part: group (`group1`, `group2`, ...), ungroup, color, clear.
- Rename a group: click its name, type, Enter; Escape keeps it. Another group's name joins both.
- `keyboardin` of `view` passes keys to the page while the panel has focus.
- Pin: binding, selection, group; hover marks the bindings it would move.
- Curve: a popover of `utils/easing` curves that rise 0 to 1 without turning back.
- Curve picker: families across; In, Out, InOut, OutIn down; Linear below.
- The curve button draws the curve; accent color when not linear. Floats, ints, menus only.
- `Restore default` (symbol `settings_backup_restore`): binds selected controls to their profile default.
- Restore shows while a selected control is not at its default; it is an undo step.
- Restore ignores label, color and group; pinned controls stay and count as at default.
- `Open parameters`, last after a divider: the parameter dialog of each driven operator.
- Clear removes the live rows of the control on the page shown and its auto row.
- `Reset to preset` (binding, selection, group): shown while one of its controls has `changed`; values only.
- Delete or Backspace clears the bindings of the selected controls.
- The selected group has a dashed outline with travelling dashes (`src/outline.ts`).
- Edit buttons preview their edit under the pointer.

## Drags

- Drag a bound control onto another: its binding moves, by replace or insert.
- Map rows and auto rows both move; a row without a page moves on every page.
- Drag a selection: its bindings move to that control and the next of its kind.
- An insert shows a bar on the left of the control.
- A point in a grid gap counts for the control right of it or below it.
- During a drag, controls the drop would change get a dashed outline in their new color.
- Controls that would lose their binding are dimmed.
- The preview is a planned edit from TouchDesigner, not applied.
- After a drop the marks stay until the new bindings arrive (at most 0.6 s).
- An operator with a group over the map: the footer says its group moves.
