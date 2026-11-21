# surface

Maps the controls of a MIDI controller to parameters, with ranges, curves, pages, colors and display text. Plan, terms and decisions: [PLAN.md](PLAN.md).

State: `surface.tox` with map file, pages, colors, display text, screen map, drop, moves and auto-map (phase 4). No learn yet; layout and styling of the screen map are a later phase.

## Use

- Drop `surface.tox` into a project that has `/littlelib`. To follow library updates, set `externaltox` to `op.LITTLELIB.fileFolder + '/midi/surface/surface.tox'` and turn `reloadcustom` / `reloadbuiltin` off.
- Set `Map File` to a tsv of the project; with an empty `Map File` the map lives in `table_map`.
- Targets are `<owner path below Root>:<par>` (`geo1/noise1:Amp`; `.:Par` for a par of `Root`).

| Par | Purpose |
|---|---|
| `Active` | Off: the device is released (the XL3 leaves DAW mode) |
| `Driver`, `Inport`, `Outport` | Device protocol and MIDI port names (no MIDI Device Mapper entry needed) |
| `Profile`, `Mapfile` | The two tables, synced with their files |
| `Root` | COMP the target paths are relative to (default: the parent) |
| `Follow`, `Closegaps`, `Automapped` | Auto-map the current operator of the network editor; let auto rows move up into freed controls; the auto-mapped operators (read-only) |
| `Page`, `Pages` | Current page and page count; the device's `page.next` / `page.previous` buttons change the page |
| `Relative` | Encoders send ticks instead of positions |
| `Map`, `Mapport`, `Openmap` | Screen map on / off, its port on 127.0.0.1 (one per surface COMP), open it in a window |
| `Reload` | Read the tables again and restart the device |
| `Status`, `Missing` | Device state or a table error; targets that are not found |
| Page `Controls` | One par per control, bound to its target on the current page: the live value of every control |

## In TouchDesigner

- The control pars are bound to their targets (the targets stay constant, editable pars). A change from the device, the target's own UI or a script reaches `parexec_surface`, which sends the feedback.
- Toggles read 0 / 1 and menus their index on the control pars. Pulse targets are pulsed on press and not bound.
- Targets driven by an expression or an export are not written.
- A renamed or moved target owner, and a renamed par, keep their rows: the map table and file are rewritten. An owner rename is followed at once (`opexec_targets`), a par rename at the next bind (page change, table change, `Reload`).
- A removed target is listed in `Missing`; its row stays and binds again when the target is back.
- Input counts once the device answered the start message (`Status`: ready). A new MIDI In DAT replays messages TouchDesigner buffered earlier; they are ignored.
- The device start runs one frame after `Load`: the MIDI ports follow `table_device` when they cook.

```
table_profile ─┐
table_map ─────┼─ datexec_tables ── SurfaceExt.Load
midiin ── midiin_callbacks ── SurfaceExt.Receive ── targets
parexec_surface (control pars, setup pars) ── SurfaceExt.Flush / Bind ── midiout
opexec_targets (target owners) ── SurfaceExt.Bind
lfo_poll ── chopexec_poll (while Follow is on or an operator is auto-mapped) ── Mapping.poll ── SurfaceExt.Bind
SurfaceExt.Flush ── table_state ── view (in_state ── datexec_state ── ViewExt.Send ── webserver ── page)
```

## Mapping operators

- Drop an operator on a control of the screen map: its custom pars (enabled, writable, constant mode) are written to the map from that control on. Rows the map has for these pars move there too, in their order, and keep their other cells (curve, range, label, color). Toggles and pulses go on buttons, everything else on encoders, then faders; controls that are bound are skipped. Pars that find no control on the page go to the pages after. Dropped off a control, the layout starts at the first one.
- Drop it with Shift held: the pars are auto-mapped instead. Pars that are in the map stay there: a row of the map wins. `Follow` auto-maps the current operator of the network editor, on the page shown; the next selection replaces it. Operators without usable custom pars, the surface and its content are skipped.
- An auto-mapped operator is a group in memory, not in the map: gone with the project or a reload of the extension. Its controls show in blue, with a dashed edge on the screen map. Several groups can be live; `Automapped` lists them.
- Select a control of a group: the group is outlined and gets a tab. `Save to map` writes its rows to the map and ends the group; `Remove` ends it.
- Drag the tab by its label onto a control: the group moves there. Its rows are laid out again from that control on, in their order, without gaps. A Shift-drop of an operator that is auto-mapped does the same.
- A row of the map wins over an auto row on its page, by control and by target. The auto row is hidden, not moved, and shows again when the row of the map is cleared.
- `Clear` on an auto control removes that binding; the par gets no control again in this group.
- Auto rows stay where they are when another one is cleared, moved or hidden. `Closegaps` on: the group is laid out again at every bind, in the order of its rows, which closes the gaps.
- A par added to an auto-mapped operator gets the next free control after the last row of its group; a removed par frees its control. Both are found by a check 4 times a second (as is the selection for `Follow`): TouchDesigner has no event for either. The check runs only while `Follow` is on or an operator is auto-mapped.
- A renamed or moved auto-mapped operator is kept.

## Screen map and drop

- `view` (inside the COMP; `Open Map`, or any panel that shows it) draws the controls of the profile with label, value, position and color of the current page.
- Click a control: it is selected; the footer shows its target and value. `Clear` removes its live rows on the current page (its rows of that page, or else its every-page rows), or else its auto row.
- Drop a parameter on a control: it is bound on the current page, in place of what is bound there. The pars of a group (`Tint` r, g, b) go to that control and the controls of its kind after it.
- Drop it on the left quarter of a control, or in the gap before it: it is inserted. The bindings from that control on move to the next controls of the kind, up to the first free one. Without a free control nothing happens.
- Drag a bound control onto another one: its binding moves there, by the same two rules (replace, insert). Rows of the map and auto rows both move; a row without a page moves on every page.
- Pars of the surface COMP are not bound.
- While a parameter or an operator is dragged over the map, the control a drop would use is marked: outlined (replace, or the start of an operator), or with a bar on its left (insert).
- Every edit (drop, move, clear, group move, save, remove) is a step on the undo stack of TouchDesigner (Ctrl+Z, Ctrl+Y): it brings back the rows of the map and the auto groups. Steps from before a reload of the extension do nothing.
- A new row carries the current page number. It replaces the rows of that page that use the same control or target; rows without a page stay, and the page row covers them on its control.
- The page after the last one is empty, to fill by drop. The `›` button of the map and the `Page` par reach it; the device's page buttons stay on pages with rows.
- Every edit is written to `table_map`, and through it to the map file.
- The page is served by a Web Server DAT on 127.0.0.1 only. Its socket needs the key of the session (`Key` on `view`, new on every start), so other local pages cannot send edits.
- Page and TouchDesigner exchange JSON: `state` (the controls of `table_state`, `page`, `pages`, `selected`, `status`, `groups`: operator name by group key) `hover` (`u`, `v`, `insert`: mark the control at this point; without `u`: no mark) and `hit` (`u`, `v`: which control is at this point) to the page; `select`, `clear`, `page` (`step`), `move` (`source`, `control`, `insert`), `group` (`key`, `action`: `keep`, `remove` or `move` to `control`) and `hit` (`control`, `insert`) from it. Cases: `snapshot` in `spec/vectors.json`.
- The page gets the left mouse button of the panel (`panelexec_view`): press, moves while held, release. It does not get hover.
- A drop carries no modifier keys in TouchDesigner, and the page gets no keys: Shift is the `shift` cell of the last key event of `keyboardin` (Keyboard In DAT). Its `Maximum Lines` counts the header: 3 keeps one event (`shift` and `lshift`).
- The position of a TouchDesigner drag comes from the panel values `dragrollu` / `dragrollv` (`panelexec_view`); the drop callbacks say what is dragged.
- `Map` off stops the server and the browser process of the Web Render TOP. The TOP cooks only while it is shown and the page changes.

## Profile

`profiles/<device>.tsv`: one line per control, in the order auto-map fills them.

```
control	kind	row	col	source	index
k[1-8]	encoder	1	[3-10]	ch16ctrl[13-20]	[13-20]
shift	button	2	1	ch7ctrl63	-
```

- `kind`: `encoder`, `fader`, `button`.
- `row`, `col`: grid position for the screen map.
- `source`: MIDI In channel name (`ch16ctrl13`, `ch10n37`).
- `index`: address of the control's LED and display; `-` = no feedback.
- `[a-b]` expands the line; every range of a line has the same length.

## Map

One row binds a control to a target. `-` or a missing trailing cell = default.

```
control	target	page	mode	min	max	curve	label	color
k1	noise1:Amp
k2	geo1:Size	2	-	0.1	0.6	Quadratic.In	Size	ff8000
pagedown	page.next
```

| Column | Default | Content |
|---|---|---|
| `target` | | Parameter `<owner>:<parameter>`, or an action: `page.next`, `page.previous` |
| `page` | every page | Page number from 1. A row with a page replaces the every-page rows of its control on that page |
| `mode` | by parameter | `range`, `toggle` (press flips `min` / `max`), `pulse` (`max` while pressed) |
| `min`, `max` | parameter range | Output range; `min` above `max` inverts |
| `curve` | `Linear.None` | Easing of `utils/easing`: `<Family>.<In, Out, InOut, OutIn>` (`Quadratic.In`) |
| `label` | parameter label; `Next page`, `Previous page` | Display name |
| `color` | white, auto rows blue | `rrggbb` |

- Several rows of one control drive several targets; the first one is shown.
- Rows of the map win over auto rows on their pages, by control and by target.

## Behavior

- The parameter owns the value. The session reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`. After an edit elsewhere or a page change, `syncs` returns the positions to send to the device.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Fader: ignored until it is within 0.03 of the parameter's position or crosses it (soft takeover).
- Int, menu, toggle and pulse parameters take whole values (rounded half up); the position inside a step is kept.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- Auto-map: switches on buttons, everything else on encoders, then faders, from the start control on; only controls with feedback, in profile order; overflow goes to the next page.
- Buttons are dimmed to 15 % while their value is at `min`.

## Code

| File | Content |
|---|---|
| `surface_tables.py` | Shared tsv rules |
| `surface_profile.py` | `parseProfile`, `Control`, `sourceName` |
| `surface_rows.py` | `parseMap`, `toCells`, `Row` |
| `surface_params.py` | `Param` (what a host reports per parameter), `Binding`, `resolve` |
| `surface_values.py` | `toValue`, `toPosition`, `held`, `valueText` |
| `surface_pages.py` | `bindings` (rows of a page, map rows over auto groups), `layered`, `shown`, `pageCount`, `missing` |
| `surface_automap.py` | `Group`, `lay`, `layout`, `settled` (an operator written to the map), `retargeted`, `cleared` |
| `surface_session.py` | `Session`: `bind`, `input` -> `Write` / `Action`, `states`, `syncs` |
| `surface_edit.py` | Row edits: `assign` (drop), `clear`, `span`, `shifted` (insert), `remapped` (move) |
| `surface_snapshot.py` | `stateCells` (`table_state`), `snapshot` (message for the screen map) |
| `surface.py` | `SurfaceExt`: `Load`, `Bind`, `Receive`, `Flush`, `Turn`; `Map` (the `Mapping`), `Edits` |
| `surface_mapping.py` | `Mapping`: `table_map`, its rows and target pars, `resolve`, `poll`, `state` / `apply`, rename following |
| `surface_edits.py` | `Edits`: `assign`, `move`, `clear`, `automap`, `regroup`, `release`, each an undo step |
| `surface_groups.py` | `Groups`: the auto groups and their operators, `offered` pars, `add`, `move`, `follow` (selection), `stale` |
| `surface_device.py` | `Device`: driver choice, start and readiness, feedback through `midiout` |
| `surface_targets.py` | Target pars: `find`, `address`, `describe`, `read`, `write`, `bindControls`; table `cells`, `fill` |
| `surface_pars.py` | Pages `Surface` and `Controls` |
| `midiin_callbacks.py`, `parexec_surface.py`, `datexec_tables.py`, `opexec_targets.py`, `chopexec_poll.py` | Callbacks of the COMP |
| `view/view.tox`, `view/view.py` | Screen map COMP and `ViewExt`: `Serve`, `Open`, `Send`, `Receive`, `Drop`, `Hover`, `Point`, `Mouse`, `Show` |
| `view/view_edits.py` | Dropped items and group tab actions as edits: `dropped`, `land`, `regroup` |
| `view/view.html`, `view/view.js`, `view/drag.js` | The page: markup and styles, drawing and messages, drags and drop zones |
| `view/*_callbacks.py`, `view/*exec_*.py` | Callbacks of `view`: web server, drop and hover, mouse and drag position, state table, surface pars |
| `surface_generic.py` | Driver for any profile: `decode`; no feedback |
| `surface_lcxl3.py` | Launch Control XL 3 driver: `start`, `stop`, `decode`, `feedback`, `position`, `title`. Notes: [profiles/lcxl3.md](profiles/lcxl3.md) |
| `spec/vectors.json` | Cases shared with the web port: values, texts, XL3 bytes, auto-map, edits, shifts, snapshot |

- A driver is a module with `start`, `stop`, `decode`, `feedback`, `position` and `title`. Messages are tuples of bytes.
- Tests: `tests/test_surface_*.py`.
