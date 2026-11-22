# surface

Maps the controls of a MIDI controller to parameters, with ranges, curves, pages, colors and display text. Plan, terms and decisions: [PLAN.md](PLAN.md).

State: `surface.tox` with map file, default bindings, pages, colors, display text, screen map, drop, moves, groups, auto-map, curves, reconnect and device tables for other controllers. Not built: values edited on the map, presets, the web host.

## Use

- Drop `surface.tox` into a project that has `/littlelib`. To follow library updates, set `externaltox` to `op.LITTLELIB.fileFolder + '/midi/surface/surface.tox'` and turn `reloadcustom` / `reloadbuiltin` off.
- Set `Map File` to a tsv of the project; with an empty `Map File` the map lives in `table_map`. A new map (an empty table or file, without a header) starts with the default bindings of the profile (`default`).
- Input 0 (`in_profile`): a profile table in place of `Profile`. Input 1 (`in_driver`): a driver table in place of `Driver` (`Driver table` below). An empty input counts as unwired.
- Targets are `<owner path below Root>:<par>` (`geo1/noise1:Amp`; `.:Par` for a par of `Root`).

| Par | Purpose |
|---|---|
| `Active` | Off: the device is released (the XL3 leaves DAW mode) |
| `Driver`, `Inport`, `Outport` | Device protocol and MIDI port names (no MIDI Device Mapper entry needed). A table on `in_driver` replaces `Driver`. Empty `Outport`: no output (an input-only device) |
| `Profile`, `Mapfile` | The two tables, synced with their files. A table on `in_profile` replaces `Profile`. A map file inside the project folder is stored relative to it (forward slashes); outside it stays absolute |
| `Root` | COMP the target paths are relative to (default: the parent) |
| `Follow`, `Automapped` | Auto-map the current operator of the network editor; the auto-mapped operator (read-only) |
| `Builtin` | Auto-map and operator drops also map built-in pars (off: custom pars only) |
| `Closegaps` | Close Gaps on Par Change: when the pars of the auto-mapped operator change (a mode shows or hides some), or a control is cleared or taken, its pars are laid out again without gaps (off: they keep their controls) |
| `Pollalways` | Poll Always: the surface checks 4 times a second also without auto-map, so pars an operator gets later join its group (off: it checks only while `Follow` is on or an operator is auto-mapped) |
| `Page`, `Pages` | Current page and page count; the device's `page.next` / `page.previous` buttons change the page, with `shift` held they add a page after the current one and remove the current one |
| `Relative` | Encoders send ticks instead of positions |
| `Ledminencoder`, `Ledminbutton` | LED Min Encoder, LED Min Button (0..1, default 0.15 each): the LED of an encoder at position 0 and of a button that is off. An encoder's LED grows from it to the full color of its binding with its value. One par per kind with an LED (XL3: encoders and buttons; its faders have none); button LEDs look dimmer at low levels |
| `Map`, `Mapport`, `Openmap` | Screen map on / off, its port on 127.0.0.1 (one per surface COMP), open it in a window |
| `Maprebuild` | Rebuild Map, for work on the page: runs `npm run build` in `web` (needs Node), starts the browser of the Web Render TOP again and loads the new file. The header of the page shows `Rebuilding` meanwhile. A failed build is logged |
| `Mapremote`, `Mapurl`, `Mapqr` | On: other machines reach the screen map at `Mapurl` (read-only, with the key); `Mapqr` opens its QR code. Off (default): 127.0.0.1 only |
| `Reload` | Read the tables again and restart the device. A device connected to or disconnected from the computer also restarts it |
| `Status`, `Missing` | Device state (`off`, `waiting for the device`, `ready`, `device left host mode`, `reconnecting`, `device not connected`) or a table error (profile, driver table, map); targets that are not found |
| Page `Controls` | One par per control, bound to its target on the current page: the live value of every control. A header per kind, a separator per row of the device |

- Page `Surface` has the sections `Device`, `Map`, `Auto-map` and `Screen Map`.
- A par is greyed out while it does nothing: `Driver` (a table on `in_driver`), `Profile` (a table on `in_profile`), `Relative`, `Ledminencoder`, `Ledminbutton` (driver other than `lcxl3`, or a table on `in_driver`), `Openmap`, `Maprebuild` and `Mapremote` (`Map` off), `Mapurl` and `Mapqr` (`Map` or `Mapremote` off).

## In TouchDesigner

- The control pars are bound to their targets (the targets stay constant, editable pars). A change from the device, the target's own UI or a script reaches `parexec_surface`, which sends the feedback.
- Toggles read 0 / 1 and menus their index on the control pars. Pulse targets are pulsed on press and not bound.
- Targets driven by an expression or an export are not written.
- A renamed or moved target owner, and a renamed par, keep their rows: the map table and file are rewritten. An owner rename is followed at once (`opexec_targets`), a par rename at the next bind (page change, table change, `Reload`).
- A removed target is listed in `Missing`; its row stays and binds again when the target is back.
- Input counts once the device answered the start message (`Status`: ready); a driver without a handshake (generic without `ready`) is ready at once. A new MIDI In DAT replays messages TouchDesigner buffered earlier; they are ignored.
- The device start runs one frame after `Load`: the MIDI ports follow `table_device` when they cook. A port the MIDI operators cannot open (a warning on the operator): `device not connected`. Nothing is sent while `midiout` has no open port.
- A device connected to or disconnected from the computer (`execute_devices`, any device): the ports in `table_device` are emptied, `Status` is `reconnecting`, and 30 frames after the last change `Load` restarts the device. Map, pages, the auto group and the positions of faders and buttons stay.

```
table_profile, in_profile ── switch_profile ─┐
in_driver ───────────────────────────────────┼─ datexec_tables ── SurfaceExt.Load
table_map ───────────────────────────────────┘
execute_devices ── SurfaceExt.Reconnect ── Device.reconnect ── SurfaceExt.Load (30 frames later)
midiin ── midiin_callbacks ── SurfaceExt.Receive ── targets
parexec_surface (control pars, setup pars) ── SurfaceExt.Flush / Bind ── midiout
opexec_targets (target owners) ── SurfaceExt.Bind
lfo_poll ── chopexec_poll ── SurfaceExt.Poll ── Mapping.poll ── SurfaceExt.Bind; Joins.check ── Undo.commit
SurfaceExt.Flush ── table_state ── view (in_state ── datexec_state ── ViewExt.Send ── webserver ── page)
SurfaceExt.Bind ── table_bindings ── view (in_bindings ── datexec_state ── ViewExt.Publish ── webserver ── page)
```

## Mapping operators

- Drop an operator on a control of the screen map: its custom pars (enabled, writable, constant mode) are written to the map from that control on, as a group. Dropped off a control, the layout starts at the first one.
- `Builtin` on: auto-map and drops also take the built-in pars, after the custom ones, except those of the pages every operator of its family has (`Common`; COMPs also `Extensions`; SOPs have none).
- Layout: toggles and pulses go on buttons, everything else on encoders, then faders; controls that are bound are skipped. Pars that find no control on the page go to the pages after.
- A group is the rows with the same `group` cell. A dropped operator names its group by its owner path (`geo1/noise1`); the name follows a rename of the operator.
- Rows the map has for these pars move into the group and keep their other cells (curve, range, label, color). The group is laid out in the order of the pars of the operator. Dropping the operator again lays the group out from the new control on.
- Select a bound control: a tab bar sits above its cell, or above the first cell of its group. A control in a group (of the map or the auto group) shows the part of the group only; name, color, pin and clear of the control show for a control outside a group. Its buttons are icons; the name of a button shows on hover.
- Group part of the bar (the control is in a group): the name of the group, sort, color, remove. Drag the name onto a control: the group moves there, without gaps and in the order of the pars of its operator: bindings that were moved inside the group are back in that order. Rows whose target is missing stay.
- Sort lays the group out again where it is, in the order of the pars of its operator: everything but toggles and pulses from the first encoder or fader the group has, toggles and pulses from its first button. Gaps close and bindings that strayed are back in line. Rows without a page get the page shown. The button shows only when a sort would change the group (none on a pinned group); it refreshes when the bindings change, not when the pars of an operator are reordered.
- Color sets the `color` cell of every row of the group; `Default color` empties it. Remove deletes the rows of the group from the map.
- Binding part of the bar: the name of the control, color (the rows of that control) and clear.
- Restore default (tab bar of a binding, of a control in a group after a divider, of a selection; symbol `settings_backup_restore`): each selected control that has a default binding in the profile (`default`) is bound to it again on every page, in place of its rows and auto rows; an undo step. The button shows while a selected control is not at its default: a binding of another target, a page row, no binding. A control without a binding that has a default gets a tab bar with its name and this button. Label, color and group of a row at its default do not count. Pinned controls stay and count as at their default. Under the pointer it previews its edit.
- Last in the bar, after a divider: `Open parameters` opens the floating parameter dialog of each operator the selected binding, bindings or group drive, once per operator. Actions open nothing: no button while only actions are selected.
- The group of the selected control has a dashed outline whose dashes travel slowly: one loop around each patch of its cells that touch (`src/outline.ts`). The tab bar sits above it.
- A dropped parameter and a dropped operator get a color of the palette (`core/colors.py`; `spec/palette.json` for the page): the one with the lowest weight, 1 for each row of the map that has it and 3 more for each row on a control next to the new ones. With equal weights the colors are tried in an order that keeps each far from the one before. The pars of one drop share a color; a group that has a color keeps it; a saved auto group gets one.
- A par the operator gets later joins its group: on the next free control after the last row the group has on controls of its kind, in the color of the group; an undo step. A group is the group of an operator while all its rows target that operator and it is named by its owner path. A par cleared from the group stays out; a change of `Builtin` adds none. Found by the check 4 times a second. A par that is only enabled (a mode shows it) is not new. Needs the poll: `Pollalways`, `Follow` or an auto-mapped operator.
- While an operator that has a group is dragged over the map, the footer says that its group moves to the drop.
- `Follow` auto-maps the current operator of the network editor instead: the auto group. It starts at the control selected on the map (the first one in profile order), on the page shown, or at the next free control after it; with no control selected, where the auto group before started. The next selection replaces it; operators without usable pars, the surface and its content are skipped.
- The auto group lives in memory: gone with the project or a reload of the extension. Its controls show in blue with a dashed edge; `Automapped` names its operator.
- The bar of the auto group has sort (laid out again from its start), `Save to map` (its rows become a group of the map) and remove, and no color. With `Follow` on, a removed auto group comes back at the next check while its operator is current.
- A row of the map wins over an auto row on its page, by control and by target. The auto row is hidden, not moved, and shows again when the row of the map is cleared.
- Clear on an auto control removes that binding; the par gets no control again in this group.
- Auto rows stay where they are when another one is cleared, moved or hidden. A group that is moved is laid out again from its start, in the order of the pars of its operator.
- A par added to the auto-mapped operator gets the next free control after the last row; a removed par frees its control. Both are found by a check 4 times a second (as are the selection for `Follow` and new pars of operators with a group): TouchDesigner has no event for either. The check costs about 0.1 ms.

## Screen map and drop

- `view` (inside the COMP; `Open Map`, or any panel that shows it) draws the controls of the profile with label, value, position and color of the current page, laid out like the device (`width`, `height`, `join` of the profile).
- Each binding has a light in its color, by type: float an arc or bar (from the middle when the range crosses 0), int segments, menu one lit segment, toggle solid or dim, pulse, momentary and action hollow. More segments than the control shows (encoder 8, fader 16, button 5): an int draws as a float; a menu shows a window that follows its item and fades at a cut end. A toggle, pulse or momentary on an encoder or fader is full when on. A bound encoder or fader has a mark in its color at its origin and a track tinted with it, so 0 still shows its color. A value change makes the light glow.
- A button with a printed icon (profile `icon`) draws its light as that icon: in the color and state of the light (lit, dim, an outline at rest for a pulse, a momentary or an action, glow). Unbound: the icon in the tone of an empty track. The icon sits below the legend.
- `?` or the question mark button of the header shows the control names.
- A bound button with an icon shows its label above the icon; one bound to an action (the page buttons) keeps its legend.
- Curve (tab bar: a binding, the selected bindings; a control in a group has it after a divider): a popover with the curves of `utils/easing` that rise from 0 to 1 without turning back, families across, In, Out, InOut and OutIn down, Linear below. It sets the `curve` cell of the rows (Linear empties it; action rows have none); an undo step. The button draws the curve, in the accent color when it is not linear. Only floats, ints and menus have it.
- The magnet button of the header shows where each bound fader is at the device: a white line. While it waits for soft takeover, the travel left to its parameter is outlined. The positions of faders stay known when the map changes. An encoder the host sets (XL3) has no indicator.
- The header names the device; the status shows with `?` or while the device is not ready.
- A control without a binding that is moved or pressed shows its position in a neutral tone, with a glow that fades after 1.8 s.
- Click a control: it is selected; the footer shows its label, value (IBM Plex Mono on a plate) and target (mono). A press on empty space of the map (a gap, the area without controls) clears the selection.
- Select several controls:
  - Drag a rectangle from empty space or from a control without a binding: the bound controls it touches are the selection. With Ctrl they join the selection, with Shift they leave it.
  - Ctrl click: the control joins the selection or leaves it.
  - Shift click: the selection is the bound controls in the rows and columns from the control clicked last to this one.
  - The panel in TouchDesigner passes the page no keys: `view` sends Ctrl and Shift of the panel to the page (`keys`).
  - `Selected` of `view` holds the names, separated by spaces.
- Controls without a binding do not count in a selection that holds a binding: one binding beside them acts as one selected control. When the selected bindings are all the controls of one group on the page shown, the bar is the part of that group only, and the footer shows the name of the group and its number of controls.
- Several selected controls with a binding have a part of the tab bar: group (their rows become a new group `group1`, `group2`, ... with one color), ungroup (their rows leave their groups), color and clear. When all of them are in one group, the bar starts with the part of that group. Drag one of them onto a control: all their bindings move there and to the controls of its kind after it, in profile order, without gaps and in place of what is bound there.
- Rename a group of the map: click its name in the tab bar, type, Enter (Escape leaves the name). The name of another group joins the two. In TouchDesigner `keyboardin` of `view` passes the keys to the page while the panel has the focus.
- Ungroup (of a group, or of selected bindings): the rows stay in the map, in no group, each with a color of its own. The first row of a group that ends keeps the color of the group.
- Pin (tab bar: a binding, the selected bindings, a group): the rows keep their controls on every page. A pinned cell has a pin mark. The rows of other pages on those controls move to the next free control of their kind on their page; without room there to the next page with room (a new page after the last one). A group is not split: when its page has no room, all its rows of that page move together. A row without a page needs a control that is free on every page.
- A group whose rows share controls across pages is laid out once when it is pinned, in the order of the pars of its operator, from its first control. It is not pinned when a kind (encoders and faders, buttons) has fewer free controls than it has rows; the footer says so while the pointer is on the pin button, which also marks the bindings it would move.
- Nothing lands on a pinned control: drops of pars and operators, moves, inserts, group moves and auto-map skip it on every page, and a drop on it does nothing (`Pinned: unpin to change` in the footer, the `not-allowed` cursor in a browser). Pinned bindings and pinned groups do not move or sort; clear, color and remove work. A par that joins a pinned group is pinned too, or stays out when no control of its kind is left.
- Unpin: the rows get the page shown. The auto group has no pin: save it to the map first.
- Clear in the tab bar removes the live rows of a control on the current page (its rows of that page, or else its every-page rows) and its auto row. A binding placed on a control replaces the auto row there. A dropped par that has a row on the page keeps its group and color: the row moves. Delete or Backspace clears the bindings of the selected controls.
- Drop a parameter on a control: it is bound on the current page, in place of what is bound there. The pars of a group (`Tint` r, g, b) go to that control and the controls of its kind after it.
- Drop it on the left quarter of a control, or in the gap before it: it is inserted. The bindings from that control on move to the next controls of the kind, up to the first free one. Without a free control nothing happens.
- Drag a bound control onto another one: its binding moves there, by the same two rules (replace, insert). Rows of the map and auto rows both move; a row without a page moves on every page. A row keeps its group. Pinned controls are skipped.
- Pars of the surface COMP are not bound.
- While a parameter is dragged over the left quarter of a control or the gap before it, a bar on the left of the control marks the insert.
- A point in a gap of the grid counts for the control right of it or below it, so a drag over the map always has a target. After a drop the marks stay until the new bindings arrive (at most 0.6 s).
- During every drag (a parameter, an operator, a bound control, the name of a group in the tab bar) the controls the drop would change get a dashed outline, in the color of the binding they would get; controls that would lose their binding are dimmed. The page asks TouchDesigner for this preview: the edit is planned, not applied.
- Every edit (drop, move, clear, color, group move, sort, save, remove) is a step on the undo stack of TouchDesigner (Ctrl+Z, Ctrl+Y): it brings back the rows of the map and the auto group. Steps from before a reload of the extension do nothing.
- A new row carries the current page number. It replaces the rows of that page that use the same control or target; rows without a page stay, and the page row covers them on its control.
- The page after the last one is empty, to fill by drop. The next-page button of the map and the `Page` par reach it; the device's page buttons stay on pages with rows.
- The header shows every page as a small map of the device (a dot per control in the color of its binding; from the `bindings` message): a click shows that page. `Add a page after this one` inserts an empty page after the page shown and shows it; the rows of the pages after it, also those of the auto group, move one page on. `Remove this page` deletes the rows of the page shown (auto rows: their pars get no control again in the auto group) and shows the page before it; the pages after it move one page back. Rows without a page stay. Both are undo steps; an undo also shows the page from before. Shift + next page and Shift + previous page on the device do the same.
- Every edit is written to `table_map`, and through it to the map file.
- The page is served by a Web Server DAT on 127.0.0.1 only. The page and its socket need the key of the session (`Key` on `view`, new on every start; compared with `hmac.compare_digest`), so other local pages cannot load it or send edits.
- Other requests get an error page (`view/error.html`; no scripts, no echo of the request, `Cache-Control: no-store`): no or wrong key 403, a path other than `/` 404, a method other than GET 405 (`Allow: GET`), the built page missing 500.
- `Mapremote` on: the server listens on every network address of the machine. Another machine opens the address of `Mapurl` (`http://<address>:<Mapport>/?key=<Key>`; the key changes with every start). Without the right key: the 403 page. `Mapqr` opens a window with the QR code of `Mapurl` at the cursor, moved so that all of it is on that display (`view/window_qr`; the code: `view/script_qr`, a Script TOP with the OpenCV of TouchDesigner, made on this machine). It does nothing while `Mapurl` is empty. The connection has no TLS: the key and the edits cross the network in plain text, so use it on a trusted network only. The page uses pointer events: drags work with a mouse, a finger and a pen.
- `table_bindings` lists the first binding of each control on every page (`page`, `control`, `target`, `label`, `color`, `group`, `auto`), without values; `table_state` holds the page shown, with values.
- Page and TouchDesigner exchange JSON. [spec/protocol.json](spec/protocol.json) (JSON Schema) defines every message; `core/protocol.py` holds the same shapes as typed dicts, and a test compares the two. The page generates its types from the schema. Examples: `messages` in `spec/vectors.json`.
- To the page: `state` (the page shown, with values, the selection and the status), `bindings` (every page, without values; `unsorted`: the groups a sort would change; `restorable`: the controls a restore would change, from the plans of `Edits.restore`, `view/restores.py`), `hover` / `leave` (a TouchDesigner drag is over a point, or gone), `locate` (which control is at this point: a drop), `changes` (the answer to a preview, with a `note` for the footer), `keys` (Ctrl and Shift held over the panel).
- From the page: `select`, `page`, `hit` (the answer to `locate`), `preview` (what would an edit change: one of the edits, or `drop` for the dragged items), `open` (the parameter dialogs of the operators of a target; not an edit), and two edits. `select` names every selected control. `act` is an action on a target: `move` (to a control), `remove`, `sort`, `keep` (save the auto group), `group`, `ungroup`, `add` (a page after a page), `restore` (the default bindings of a control or the selection). `page` takes any `step`: the overview jumps. `update` sets properties on the rows of a target: `color`, `group` (the new name of a group) and `pin` (true: pinned, false: onto the page shown). `pinned` of a control in `state` marks a pinned binding.
- A target is `{kind, name}`: `control` (the binding of that control), `selection` (the bindings of the selected controls: the host holds the selection), `group` (a group of the map), `auto` (the auto group) or `page` (the page numbered `name`). A new action is a value of `action`, a new property a key of `properties`: no new message type. A target without the action does nothing.
- The page gets the mouse of the panel (`panelexec_view`): every move over it, and of the left button the press and the release. A cursor that left the panel is put on the top left pixel of the page: a point outside the page is not passed on, and the button it hovered would keep its tooltip.
- A drop carries no modifier keys in TouchDesigner, and the page gets no keys: no edit depends on one.
- The position of a TouchDesigner drag comes from the panel values `dragrollu` / `dragrollv` (`panelexec_view`); the drop callbacks say what is dragged.
- `Map` off stops the server and the browser process of the Web Render TOP. The TOP cooks only while it is shown and the page changes.

## Profile

`profiles/<device>.tsv`: one line per control, in the order auto-map fills them.

```
control	kind	row	col	source	index	width	height	join	legend	icon	size	default
k[1-8]	encoder	1	[3-10]	ch16ctrl[13-20]	[13-20]
pageup	button	2	1	ch1ctrl106	106	-	-	page	Page	chevron-up	-	page.previous
display	display	1	1	-	-	2	1
```

- `kind`: `encoder`, `fader`, `button`; on the screen map only: `display` (page number), `fixed` (a printed control that sends nothing, e.g. `Mode`), `space` (an empty place, drawn as nothing; with a `size` the control joined before it reaches to it, as to the Novation button: the gap after `Mute / Select`).
- `row`, `col`: grid position for the screen map.
- `source`: MIDI In channel name (`ch16ctrl13`, `ch10n37`); `-` for `display`, `fixed` and `space`.
- `index`: address of the control's LED and display; `-` = no feedback.
- `width`, `height` (default 1): grid tracks the control spans.
- `join`: controls with the same name are drawn as one shape (split buttons, stacks).
- `legend`: printed label; shown while the control has no binding, and on an icon button bound to an action. `icon`: printed symbol, a name listed in `web/src/icons.ts` (glyphs of Material Symbols Rounded) (another name draws nothing).
- `size`: width in px on the map where the control is narrower than its tracks (the XL3's Novation button: 40). It sits at the end of its tracks; the control joined before it reaches to it.
- `default`: the target of the default binding of the control (an action or a parameter; `-` for a fixed kind): a new map gets one row per default, on every page, and `Restore default` binds it again. The one place defaults are declared (XL3: `pageup` `page.previous`, `pagedown` `page.next`).
- The columns after `index` are optional.
- `[a-b]` expands the line; every range of a line has the same length.

## Map

One row binds a control to a target. `-` or a missing trailing cell = default.

```
control	target	page	mode	min	max	curve	label	color	group	pin
k1	noise1:Amp
k2	geo1:Size	2	-	0.1	0.6	Quadratic.In	Size	ff8000
pagedown	page.next	-	-	-	-	-	-	-	-	1
```

| Column | Default | Content |
|---|---|---|
| `target` | | Parameter `<owner>:<parameter>`, or an action: `page.next`, `page.previous`, `page.add` (an empty page after the current one), `page.remove` (the current page) |
| `page` | every page | Page number from 1. A row with a page replaces the every-page rows of its control on that page, except pinned ones |
| `mode` | by parameter | `range`, `toggle` (press flips `min` / `max`), `pulse` (`max` while pressed) |
| `min`, `max` | parameter range | Output range; `min` above `max` inverts |
| `curve` | `Linear.None` | Easing of `utils/easing`: `<Family>.<In, Out, InOut, OutIn>` (`Quadratic.In`) |
| `label` | parameter label; `Next page`, `Previous page`, `Add page`, `Remove page` | Display name |
| `color` | white, auto rows blue | `rrggbb` |
| `group` | none | Name of the group of the row |
| `pin` | not pinned | `1`: pinned. On every page (no `page`); no other row is live on its control and every layout skips it |

- Several rows of one control drive several targets; the first one is shown.
- Rows of the map win over auto rows on their pages, by control and by target.
- The header names the columns in this order. A file may lack the columns after `target`: the next edit writes them.

## Driver table

A table on input 1 (`in_driver`) sets up the generic driver for any device. One setting per line; `-` = default.

```
setting	value
name	Desk Controller
start	F0 7E 7F 06 01 F7
ready	F0 7E
encoder	twos
feedback	value
```

| Setting | Default | Content |
|---|---|---|
| `name` | `MIDI controller` | Device name in the header of the screen map |
| `start`, `stop` | none | Messages sent to start and to release the device, in hex bytes (`B0 7F 01`; SysEx from `F0` to `F7`). The only settings that repeat, in sending order |
| `ready` | ready at start | The first bytes of the answer that makes the device ready |
| `encoder` | `absolute` | `absolute` (positions), or ticks: `offset` (64 + ticks), `twos` (two's complement, 127 = -1), `signed` (bit 6 for down, 65 = -1) |
| `feedback` | `none` | `value`: each control with an `index` gets its position (0-127) as its source message, number `index` |

- Errors show in `Status`, like map errors.

## Behavior

- The parameter owns the value. The session reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`. After an edit elsewhere or a page change, `syncs` returns the positions to send to the device.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Fader: ignored until it is within 0.03 of the parameter's position or crosses it (soft takeover).
- The session reports where each control is at the device (`physical`; unknown until it sent a position) and whether a fader waits for pickup (`pickup`).
- Int, menu, toggle and pulse parameters take whole values (rounded half up); the position inside a step is kept.
- Button on a menu or an int (mode `range`): each press steps to the next value, from the last back to the first; a release does nothing.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- Auto-map: switches on buttons, everything else on encoders, then faders, from the start control on; only controls with feedback, in profile order; overflow goes to the next page.
- Button LEDs are dimmed to `Ledminbutton` while their value is at `min`.

## Page of the screen map

`web/`: Vite, TypeScript, Vue 3, Reka UI, Tailwind 4. `view/view.html` is its build, one file with scripts and styles inlined, committed: a project needs no Node.

| Command (in `web/`) | Effect |
|---|---|
| `npm install` | Packages, and `src/protocol.ts` from `spec/protocol.json` |
| `npm run build` | Types, type check, `view/view.html`. TouchDesigner loads the file; pulse `reload` on `view/webrender` |
| `npm run dev` | Dev server on port 5183. Open `http://localhost:5183/view.html?key=<Key of view>`; the socket goes on to TouchDesigner on port 9981 (`Mapport`) |
| `npm run test`, `npm run lint`, `npm run format` | vitest (the messages of the vectors against the schema, drag edits), ESLint, Prettier |

- `src/protocol.ts` is generated (`npm run types`) and not in git.
- `npm run build` also writes `web/generated/symbols.woff2` (not in git): the Material Symbols font cut to the icons of `src/icons.ts`. To add an icon, add its code point to `ICONS` (printed icons) or to `SYMBOLS` of `src/glyphs.ts` (icons of the page) and rebuild. Its size and weight are variables in `src/styles.css` (`--icon-*`).
- Only `src/state/host.ts` talks to the host; a host in the browser replaces it.
- The page owns the geometry: `zones.ts` finds the control at a point in the laid-out cells (`data-control`).
- Design tokens (colors, fonts, radii, text sizes) are in `@theme` of `src/styles.css`. Binding colors become OKLCH tones in `src/tones.ts`. IBM Plex Sans and IBM Plex Mono (values) come from `@fontsource` and are inlined into the build: the page loads nothing from the network.
- The Web Render TOP of TouchDesigner 2025.33230 is Chromium 132.
- TypeScript is pinned to 6: `vue-tsc` 3.3 and `typescript-eslint` 8 do not support 7.
- Reka UI gives the popovers of the color and the curve button (`ColorMenu`, `CurveMenu`). Icon buttons have native `title` tooltips. VueUse measures the grid and the tab.
- vitest fails with "failed to find the current suite" from a working directory with a lower-case drive letter (`c:\`): run it from `C:\`.

## Code

| Path | Content |
|---|---|
| `core/` | No TouchDesigner. `tables` (tsv rules), `profile` (`Control`), `rows` (`Row`, `parseMap`, `toCells`, `renamed`, `pinned`, `withPage`, `withoutPage`), `events` (`Input`, `Write`, `Action`, `State`), `params` (`Param`, `Binding`), `values`, `pages` (`bindings`, `layered`, `shown`), `automap` (`Group`, `lay`, `settled`, `gathered`, `joined`), `edit` (`assign`, `clear`, `colored`, `grouped`, `packed`, `shifted`, `remapped`), `colors` (`PALETTE`, `fresh`, `tinted`), `defaults` (`defaults`: the rows of a new map, `restored`: controls bound to their defaults again), `lights` (`Light`: type, steps, index, origin of a binding), `pins` (`pin`, `unpinned`, `consolidated`, `displaced`, `pinnedGroups`), `session` (`Session`), `snapshot` (`stateCells`, `snapshot`, `bindingCells`, `bound`), `preview` (`changes`), `protocol` (the messages as typed dicts), `owners` (`driven`: the parameter targets of the rows of a target, for `open`), `paths` (`collapsed`: a path relative to the project folder) |
| `drivers/` | No TouchDesigner. `generic` (`Generic`: any profile, set up by its `Settings`; without a driver table no start, absolute encoders, no feedback), `settings` (`Settings`, `parseSettings`: the driver table), `lcxl3` (Launch Control XL 3; notes: [profiles/lcxl3.md](profiles/lcxl3.md)) |
| `comp/` | Parts of `SurfaceExt`. `help` (help texts of the pars), `mapping` (`Mapping`: `table_map`, target pars, `resolve`, `poll`, `state` / `apply`), `edits` (`Edits`, the bindings: `assign`, `move`, `pack`, `clear`, `color`, `gather`, `loosen`, `restore` each return a `Plan` and change nothing), `undo` (`Undo.commit` applies a plan as an undo step), `groups` (`Groups`, as plans too: `add`, `move`, `sort`, `remove`, `ungroup`, `color`; the auto group: `restart`, `resort`, `release`), `plans` (`Plan`, `plan`, `changed`: what a plan changes on a page; a plan can show a page), `pages` (`Pages`: `turn`, `add`, `remove` as plans), `pins` (`Pins`: `bindings`, `group`; a pin that does not fit is a plan without a change and with a `note`), `joins` (`Joins`: new pars of operators with a group), `followed` (`Followed`: the auto group, `offered` pars), `device` (`Device`: driver, start, readiness, `reconnect`, feedback), `ports` (`Ports`: `table_device`, whether the MIDI operators opened the ports), `targets` (`find`, `address`, `describe`, `read`, `write`, `bindControls`, `fill`), `pars` (pages `Surface` and `Controls`: sections, enable expressions) |
| `surface.py`, `*_callbacks.py`, `*exec_*.py`, `execute_devices.py` | `SurfaceExt` (`Load`, `Bind`, `Receive`, `Flush`, `Poll`, `Reconnect`; `Map`, `Edits`, `Groups`, `Pages`, `Pins`, `Undo`) and the callbacks of the COMP |
| `view/` | Screen map COMP: `view.py` (`ViewExt`), `clients.py` (the connected pages), `access.py` (no TouchDesigner: the answer to an HTTP request, the key check), `error.html` (the error page), `drags.py` (`Drags`, `ViewExt.Drags`: items of TouchDesigner dragged over the panel and dropped), `drops.py` (dropped items and the edits of the protocol as plans), `panels.py` (`openParameters`), `sorts.py` (`unsorted`: the groups a sort would change), `restores.py` (`restorable`: the controls a restore would change), `notes.py` (the footer notes of a drop: a group that moves, something pinned), `qr.py` (`qrImage`), callbacks, and the page (`view.html`, built from `web/`: do not edit it) |
| `web/` | Source of the page. `src/state/`: `host` (the socket), `map` (snapshot, selection, targets, intents), `lasso` (the selection rectangle), `preview` (marks and note of an edit preview), `drag` (drags in the page and from the host), `pages` (bindings of every page, page intents), `messages` (dispatch), `geometry` (layout, plate and tab of the selection), `names`. `src/zones.ts` (drop zones from the layout), `src/edits.ts` (the edit of a drag), `src/geometry.ts` (tracks and cell rectangles from the profile), `src/plate.ts` (the plate and tab around a set of cells), `src/outline.ts` (loops and rounded paths), `src/lights.ts` (the light of a control), `src/arcs.ts` (encoder arcs as paths), `src/tones.ts` (OKLCH tones of a color), `src/cells.ts` (value line), `src/icons.ts`, `src/flare.ts` (the glow of a value change), `src/colors.ts` (the swatches), `src/overview.ts` (the dots of every page), `src/components/` (`MapHeader`, `PageOverview`, `MapGrid`, `ControlCell` with `EncoderFace`, `FaderFace`, `ButtonFace`, `EncoderArc`, `FaderTrack`, `ButtonLight`; `FixedCell`, `GroupPlate`, `SelectBox`, `TabBar`, `GroupPart`, `GroupName`, `ColorMenu`, `PinButton`, `RestoreButton`, `IconButton`, `MapFooter`), `tests/` Curves: `src/easing.ts` (the curves of `utils/easing`, ported), `src/curves.ts` (picker, icon paths). Indicators: `src/pickup.ts`, `src/touch.ts`, `state/positions`, `state/touch` |
| `profiles/`, `spec/` | Device profiles; `protocol.json` (messages of page and host); `palette.json` (the colors of `core/colors.py`, compared by a test); `vectors.json`: cases shared with the web port (values, texts, XL3 bytes, auto-map, edits, shifts, snapshot, bindings, preview, messages) |

- A driver is a module (`lcxl3`) or an object (`Generic`) with `NAME`, `HANDSHAKE`, `start`, `stop`, `decode`, `feedback`, `position` and `title`. Messages are tuples of bytes.
- Tests: `tests/test_surface_*.py`.
