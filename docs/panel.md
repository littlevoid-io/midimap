# Panel

The page in `panel`: display, selection, tab bar and drags. Edit rules: [mapping.md](mapping.md).

## Display

- `panel` draws the profile's controls with label, value, position and color of the current page.
- Laid out like the device: `width`, `height`, `join` of the profile.
- Open with `Panelopen`, or any panel COMP that shows `panel`.
- The header names the device; the status shows with `?` or while not ready.
- The dot is green while the status is `ready`; the preset note follows the status when set.
- The header shows every page as a small map: a mark per control in its binding color.
- A mark covers the rows and columns its control spans (`span` of `geometry.ts`); one cell is 3x2 px.
- Page maps leave out `display`, `fixed` and `space`, and ignore `join` and `size`.
- A click on a page map shows that page.
- The draft page (empty, after the last one): dashed frame, dimmed and blurred `Draft` overlay.
- After the last page map: an empty, dimmed page map with `+`; it shows the draft: a new page at the end.
- `+` is hidden while the draft is shown.
- Reorder: drag a page map sideways; its page moves there on release (`Edit`, two or more pages).
- A press moves nothing until the pointer is 6 px away (`THRESHOLD`); a release before is a click.
- Landing: a white bar in the gap where it lands; the dragged page map dims.
- The draft does not move; nothing lands after it. `-` and `+` do not drag.
- Cursor: `grab` over a movable page map, `grabbing` from the press on; in the panel as Link Select ([cursor](#cursor)).
- The page map captures the pointer: mouse, touch and pen drag alike. No keyboard reorder.
- Remove: a `-` button at the top right of a page map, on hover or keyboard focus.
- Any page can be removed; none shows while one page is left.
- Touch (coarse pointer, no hover): `-` shows on the page shown only.
- `-` turns to the alert tone on hover; it acts at once (undo restores).
- Leaving the draft without a binding removes it; pins alone do not keep it.
- `?` or the question mark button shows control names, the status and the footer help line.
- Header and footer icons are `IconButton`s: `label` is the tooltip and `aria-label`.
- Header, right: page maps with add and remove, the mode toggle.
- Footer, left: the selection (control, binding, group).
- Footer, right: warning, note or help line, then the `?` button (`Control names`) at the end.
- The `?` icon is `ink-3`, quieter than the header icons; `ink-1` while on or hovered.
- The mode is one lock switch in the header (`ModeToggle`): `edit` or `perform`.
- Layers: numbered toggles and `+` in the header (`LayerToggle`); the layer shown is outlined, the others dimmed.
- A layer pick shows at once, also while a layer is held at the device; [layers.md](layers.md#panel).
- While Shift Layer is held, Shift bindings show dimmed, as bindings that fall through.
- Icons: `dashboard_2_edit` for `Edit`, `instant_mix` for `Perform`.
- A pick sends `switch`; the host holds the mode. A click on the current mode keeps it.

## Size

- The page renders at the pixel size of `panel` (`width`, `height` of the COMP): sharp, not stretched.
- `sizefromwindow` of `panel` is on: its window sets `w`, `h`.
- `resolutionw`, `resolutionh` of `webrender`: `parent.Panel.Resolution[0]`, `[1]`, a dependable property.
- `panelexec_panel` watches `screenw`, `screenh`; `View` (`panel/view.py`) takes the new size.
- Pace (`Resize`): the first change at once, then at most one size every `THROTTLE` (100 ms), then one after the last.
- Nothing runs per frame while the size holds.
- Page size: 16 to 8192 px per side.
- `dpiscale` of `webrender` keeps its default (monitor 0): a CSS pixel of the page is one panel unit.
- Pointer: `u`, `v` stay normalized to the page (`interactMouse`, `pointer`); the page multiplies by its viewport.
- The page lays out from its element sizes (`useElementSize`): a resize needs no reload.

### Held frame

- `panel` shows `null_view`: `switch_view` picks the live `webrender` or the held frame.
- Held frame: `cache_hold` (one image), blurred by `blur_hold`, stretched to the panel.
- A new size: `Held` turns on; `cache_hold` takes the live frame (`activepulse`) in that frame.
- Only a frame of the page is taken: `webrender` without a frame (alpha 0) keeps the frame held before.
- The size reaches `webrender` one frame later, when its texture turns black for about 4 frames.
- More sizes while held: straight to `webrender`; the held frame stays.
- Release: the page reported the last size (`link.size`) and `webrender` holds a frame (alpha above 0).
- Frame check: `webrender.sample` at the centre and near the top left (`POINTS`).
- While a release is pending a look runs once per frame (`View.look`); none otherwise.
- During a drag held and live alternate: a live frame shows whenever it arrives before the next size.
- Live: `switch_view` pulls only `webrender`; `cache_hold` and `blur_hold` do not cook.

### Stall workaround

- TouchDesigner 2025.33230 (CEF), after a user drag of the window edge; two stalls measured.
- One: the page keeps an older `innerWidth`; `webrender` stays black and stops cooking.
- Two: the page reported the new size; `webrender` stays without a frame for seconds.
- Cooking `webrender` or setting its resolution again ends neither; damage to the page (a repaint) does.
- The page repaints itself after every `resize`, before its `link.size` (`web/src/weblink/repaint.ts`).
- Host (`Release`, `panel/stall.py`): no release yet 100 ms (`WAIT`) after the size: `link.repaint`.
- Then a repaint request at most every 100 ms (`INTERVAL`).
- Each new size starts those bounds again.
- 3 s (`LIMIT`) without a release: one warning; looks end, the held frame stays.
- A later `link.size` of that size starts the looks again.

### Window

- `Panelopen` opens `window_panel` (Window COMP, borders, resizable) at `Panelx`, `Panely`, `Panelwidth`, `Panelheight`.
- Units: panel units (`dpiscaling` Use DPI Scale), from the bottom left of the primary display.
- An open window comes to the front where it is (`setForeground`).
- The window's place goes to those pars (`Place.store`) when a resize settles and when the pointer enters or leaves.
- Also before a project save (`execute_save` of `midimap`): the save stores the place.
- A move followed by a close without the pointer entering again is not stored: a window has no move or close event.
- A place on a display that is gone: `single` (Keep on Single Display) of `window_panel` shifts the window onto a display.
- A viewer opened another way (network editor, shortcut) opens at the last `w`, `h`; its place is not stored.

## Cursor

- The page in `webrender` reports its CSS cursor; `panel` shows it ([web link](../src/midimap/weblink/README.md)).
- Only that page sets it: it claims the role with a one-time code from `executeJavaScript`.
- Shown: hand (`pointer`, `grab`, `grabbing`), text, cross (`crosshair`), busy; others the arrow.
- Drive cursors (`move`, `ns-resize`) have no TouchDesigner cursor: the arrow.
- Outside the panel and after the page's socket closes: the arrow.

## Encoder size

- The ring is 26 px, right of the value line.
- A cell of 38 x 78 px or larger puts the ring above the value line.
- There it grows: 6 px from the right, 4 px from the label and value lines.
- The left space is at least 6 px; a narrow cell keeps the ring above the value line.
- Ring, lit arcs, pickup indicator and virtual knob scale with it (`viewBox` of `EncoderArc`).
- A container query on the face (`EncoderFace`): cell sizes follow the profile, not the viewport.

## Tooltips

- Every icon button, mode item, page map, preset name, group and binding name has a tooltip (`PanelTooltip`).
- No tooltip: color swatches, curve picker items, labels, dots and footer fields.
- Opens after 400 ms of hover; a neighbour within 300 ms opens at once.
- Closes when the pointer leaves, on a press and on a click.
- A shortcut shows after the text: `?` for names, `Delete` for clear.
- None opens during a drag, the lasso or a drop from TouchDesigner.
- Focus opens one from the keyboard only; touch opens none.
- In the Web Render TOP a hover through `interactMouse` opens one; leaving closes it.
- A changed value: an accent dot at the top right of its cell (`changed`).
- A recall warning (`warning`, e.g. `missing`) replaces the value line, in the alert tone (`--color-alert`); below a printed icon.

## Perform

- `Perform` hides selection, plate, tab bar, page add and remove; Delete and drags do nothing.
- Drops from TouchDesigner bind nothing in `Perform`: footer note ([mapping](mapping.md#drops)).
- Ctrl+C copies nothing in `Perform`; Ctrl+V is refused with a footer note.
- A bound cell carries the gesture of its kind (`web/src/components/perform`); unbound cells do nothing.
- Fader: vertical drag from the press, relative to the host position; a tap sends nothing.
- Encoder: vertical and horizontal drag; up or right is more.
- Travel: the fader's track height, 200 px for an encoder; Shift x0.1, not on touch.
- A held drag goes on outside the panel; the release outside ends it.
- Wheel: one step per notch; Shift fine. Double click: reset to the preset value.
- Button: 1 on press, 0 on release, cancel or lost capture.
- Each gesture captures its pointer: two fingers drive two cells.

## Hover

- Two hovers, one at a time but for the value hover fade-out: cell hover (select or drag), value hover (drive).
- Cell hover: raised fill and rim, in `Edit` only.
- Value hover: over a drive hit area, and during a drive drag.
- Hit area: the padded shape in `Edit`, the whole bound cell in `Perform`.
- Value hover: the light glows at half a flare (`--hover-glow`).
- Fader: a knob outline at the parameter position, filled with the cell.
- Encoder: a knob outline across the ring at the parameter position.
- The physical line or tick (pickup indicator) stays above the knob.
- Picked up, the knob frames the physical line; while waiting, it ends the travel outline.
- Button: an outline 3 px around the LED or printed icon.
- Fades in 120 ms; fades out 260 ms after 180 ms, ease-out quart (`--hover-*`, `lights.css`).
- Moving on to the cell hover: the cell hover shows at once, the value hover fades out.
- Reduced motion: no fades. Unbound cells show neither hover.
- A dragged fader or encoder shows no press fill; a pressed button does.
- `Area.aimed` (`perform/area.ts`) sets `.drive.aimed`; the cell sets `--hover` with `:has()`.
- Hover tracks plain `pointermove` without buttons; `pointerleave` clears it, also off the page.

## Drive in Edit

- With `editDrive` (par `Paneldriveinedit`), `Edit` drives from three hit areas: LED, fader track, encoder arc.
- Hit area: the shape grown by `PAD` px; the drive element covers the cell and tests the press point.
- A press it takes is marked `defaultPrevented`: the cell starts no drag and selects nothing.
- Any other press goes on to the cell: select, cell drag, rectangle as before.
- Rules: [values.md](values.md#drive-in-edit).

## Presets

- The `display` cell is laid out like a control cell: name on the label line, page on the value line.
- Name: `text-label` medium, at the label inset (5 px top, 9 px left); hover fill reaches into the inset.
- `Live`: `sensors` icon and quieter ink (`ink-2`), in the cell and the list.
- A click on the name renames it in place; not for `Live`. A cut name shows in full in its tooltip.
- `differs`: the accent dot at the top right, as `changed` on a control cell.
- Value line: `Page 1 / 3` (`text-value`, `ink-3`), below the name so it does not read as part of it.
- Label line, right: Save and Reset (tab bar size), dimmed while `Live` is current.
- Name and `expand_more` fill the label line up to the buttons, with a 4 px gap.
- `expand_more` opens the list below the cell: `Live`, a divider, then the presets; the current one is checked.
- A pick recalls and closes the list. Rows: `h-7`, `text-label`, check and icons 16 px.
- Row actions show on hover or keyboard focus and keep their space: duplicate, then delete apart.
- Delete turns to the alert tone on hover; it acts at once (undo restores).
- The `Live` row duplicates into a new preset, from the place of delete.
- Then the list closes and the name field opens.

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
- With `positions` (par `Panelhardwarepositions`), each bound fader shows its device position as a white line.
- `Panelhardwarepositions` off: values only, no pickup indicator; the page has no button for it.
- A fader waiting for takeover has the travel left outlined.
- The value hover adds a virtual knob on encoders and faders ([Hover](#hover)).
- Fader positions survive map changes. An encoder the host sets (XL3) has no indicator.
- An unbound encoder or fader that moves shows its position in a neutral tone; the glow fades in 1.8 s.
- An unbound button pressed at the device lights in that tone while held; it fades out 240 ms after release.
- That light ends at the physical release, also after a layer change or page turn bound the control.
- A page press of an unbound cell lights nothing: only the press fill shows.

## Selection

- Click a control: selected; the footer shows label, value (mono, on a plate) and target.
- A press on empty space clears the selection.
- Rectangle from empty space or an unbound control: selects the bound controls it touches.
- Empty space: anywhere on the page, header, footer, grid gaps and margins included.
- No rectangle from buttons, fields, the tab bar or a bound cell (its press drags).
- One `pointerdown` listener on the page root starts it (`src/state/lasso.ts`).
- Rectangle with Ctrl adds, with Shift removes.
- While dragged, cells show as selected what the release would select (`lassoed`, `src/select.ts`).
- The preview follows Ctrl and Shift, also pressed without a move; the host hears only the release.
- After the release the preview stays until the next state; a cancelled drag shows the selection before.
- Ctrl click toggles a control; Shift click selects rows and columns from the last click.
- `panel` passes Ctrl and Shift of the panel to the page (`keys`).
- `Selected` of `panel` holds the names, separated by spaces.
- Unbound controls do not count in a selection that holds a binding.
- Selected bindings that are a whole group on the page shown act as that group.
- The footer then names the group and its number of controls.

## Tab bar

- A tab bar sits above the top left cell of an island: cells of the plate whose plates share an edge.
- Which island (`carrier`, `src/islands.ts`): the one holding a selected cell.
- Selected cells on several islands, or the whole group: the island whose top left cell is highest, then leftmost.
- Other islands: a plain plate, cell corners plus 4 px; the frosted tab glass stays on the tab (`tabArea`).
- Its buttons are icons; the name shows on hover.
- Which actions show: `toolsOf` (`src/tools.ts`), only those that change something on the layer shown.
- Group part: name, sort, color, remove. Drag the name onto a control: the group moves.
- Sort shows only when it would change the group; never on a pinned group.
- Sort: non-buttons from the group's first encoder or fader, toggles and pulses from its first button.
- Color sets the `color` of every row; `Default color` empties it.
- One selected binding: its actions are on the control tab ([Control tab](#control-tab)).
- Selection part: name (`3 bindings`), group (`group1`, `group2`, ...), ungroup, color, curve, pin, clear.
- Binding or selection name: drag it onto a control, as a drag of the cells.
- A pinned binding, or a selection of pinned ones, has a plain name: no drag.
- Rename a group: click its name, type, Enter; Escape keeps it. Another group's name joins both.
- `keyboardin` of `panel` passes keys to the page while the panel has focus.
- A key with Ctrl reaches the page as a `keydown` event of its own (`panel/keys.py`): `sendKey` drops the Ctrl flag.
- Pin: binding, selection, group; hover marks the bindings it would move.
- Curve: a popover of `core/easing` curves that rise 0 to 1 without turning back.
- Curve picker: families across; In, Out, InOut, OutIn down; Linear below.
- The curve button draws the curve; accent color when not linear.
- Curves: floats, ints, menus on encoders and faders. A button's curve does nothing (`core/drive.py`).
- The curve of one control: in its cell or on its control tab ([Curve indicator](#curve-indicator)).
- `Restore default` (symbol `settings_backup_restore`): binds selected controls to their profile default.
- Restore shows while a selected control is not at its default; it is an undo step.
- Restore ignores label, color and group; pinned controls stay and count as at default.
- `Open parameters`, last after a divider: the parameter dialog of each driven operator.
- Main tab: open parameters of a group or several bindings; of one binding on the control tab.
- Clear removes the live rows of the control on the page shown and its auto row.
- `Reset to preset` (binding, selection, group): shown while one of its controls has `changed`; values only.
- Delete or Backspace clears the bindings of the selected controls.
- Ctrl+C, Ctrl+X, Ctrl+V (Cmd on macOS): copy, cut and paste of the selected bindings ([mapping](mapping.md#copy-and-paste)).
- No key acts while a text field has focus; there the keys edit the text.
- The selected group has a dashed outline with travelling dashes (`src/outline.ts`).
- Edit buttons preview their edit under the pointer.

## Curve indicator

- `CurveIndicator` draws the curve with `curvePath`, the function of the value math.
- Not linear: accent color. Linear: muted (`ink-4`).
- A click opens the curve picker (`CurveMenu`); a pick sets the curve of that control.
- `Perform` and auto rows: it shows, takes no press, opens nothing.
- Unbound controls, buttons and actions: none.
- Coarse pointer: the hit area grows 6 px per side (22 px to 34 px).
- Where: in the cell from `CURVE_CELL` (112 px) wide, else on the control tab (`curveInCell`).
- 112 px: a small encoder keeps 45 px of value line, six mono characters.
- `Perform` hides the control tab: cells narrower than 112 px show no curve there.

### In the cell

- Encoders and faders: bottom right corner, 4 px from the edges, 22 px.
- A small encoder (below 38 x 78 px): left of its ring, on the value line.
- The encoder value line ends before it (`.curved` cell, `EncoderFace`); faders have the corner free.
- A layer over the cell (`CellCurve`), not inside it: a button holds no button.
- The layer takes no pointer: presses beside the curve and drops reach the cell.
- No selection needed; the click does not select the control.

## Control tab

- One selected bound control has a control tab (`ControlPart`): its actions only.
- In a group: its buttons sit right of the group tab (`ControlTab`); left where they would pass the right edge.
- Look (`ControlOutline`): neutral glass, 1 px `hair-2` outline, as tall as the group tab.
- Outer top corner: tab radius. It reaches 9 px under the group tab (`controlTab`, `plate.ts`).
- Cut by the area of the group and its edge: it shows only beside the group tab.
- Its top edge ends at the rounded corner of the group tab.
- Outer bottom corner over the straight top edge of the group plate: square, the sides end at the plate.
- Elsewhere (other cells, unbound cells, no cell): tab radius; the bottom edge runs to the group tab.
- Partly over the plate: the bottom edge shows only outside the plate.
- No outline around the cell: the selected cell keeps its own ring, in any row of the group.
- Outline and glass take no pointer; only the buttons do.
- Outside a group: the tab of the plate is the control tab; no second tab.
- Title: the control name (`k2`), not the parameter label. It drags the binding.
- Outside a group: color, pin. In a group the group holds them.
- Both: curve (narrow cell only), reset, restore, clear, then `Open parameters`.

## Drags

- Drag a bound control onto another: its binding moves, by replace or insert.
- Map rows and auto rows both move; a row without a page moves on every page.
- Drag a selection: its bindings move to that control and the next of its kind.
- The binding or selection name in the tab bar starts the same drag (`DragName`).
- It reaches cells whose press drives (Drive in Edit), e.g. page and transport buttons.
- An insert shows a bar on the left of the control.
- A point in a grid gap counts for the control right of it or below it.
- During a drag, controls the drop would change get a dashed outline in their new color.
- Controls that would lose their binding are dimmed.
- The preview is a planned edit from TouchDesigner, not applied.
- After a drop the marks stay until the new bindings arrive (at most 0.6 s).
- An operator with a group over the panel: the footer says its group moves.
