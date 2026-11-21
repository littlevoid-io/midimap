# surface

Maps the controls of a MIDI controller to parameters, with ranges, curves, pages, colors and display text. Plan, terms and decisions: [PLAN.md](PLAN.md).

State: `surface.tox` with map file, pages, colors, display text, screen map, drop, moves, groups and auto-map (phase 4). No learn yet; layout and styling of the screen map are a later phase.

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
| `Follow`, `Automapped` | Auto-map the current operator of the network editor; the auto-mapped operator (read-only) |
| `Page`, `Pages` | Current page and page count; the device's `page.next` / `page.previous` buttons change the page |
| `Relative` | Encoders send ticks instead of positions |
| `Map`, `Mapport`, `Openmap` | Screen map on / off, its port on 127.0.0.1 (one per surface COMP), open it in a window |
| `Mapremote`, `Mapurl`, `Mapqr` | On: other machines reach the screen map at `Mapurl` (read-only, with the key); `Mapqr` opens its QR code. Off (default): 127.0.0.1 only |
| `Reload` | Read the tables again and restart the device |
| `Status`, `Missing` | Device state or a table error; targets that are not found |
| Page `Controls` | One par per control, bound to its target on the current page: the live value of every control. A header per kind, a separator per row of the device |

- Page `Surface` has the sections `Device`, `Map`, `Auto-map` and `Screen Map`.
- A par is greyed out while it does nothing: `Relative` (driver other than `lcxl3`), `Openmap` and `Mapremote` (`Map` off), `Mapurl` and `Mapqr` (`Map` or `Mapremote` off).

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
SurfaceExt.Bind ── table_bindings ── view (in_bindings ── datexec_state ── ViewExt.Publish ── webserver ── page)
```

## Mapping operators

- Drop an operator on a control of the screen map: its custom pars (enabled, writable, constant mode) are written to the map from that control on, as a group. Dropped off a control, the layout starts at the first one.
- Layout: toggles and pulses go on buttons, everything else on encoders, then faders; controls that are bound are skipped. Pars that find no control on the page go to the pages after.
- A group is the rows with the same `group` cell. A dropped operator names its group by its owner path (`geo1/noise1`); the name follows a rename of the operator.
- Rows the map has for these pars move into the group and keep their other cells (curve, range, label, color). The group is laid out in the order of the pars of the operator. Dropping the operator again lays the group out from the new control on.
- Select a control of a group: the group is outlined and gets a tab with its name. `Remove` deletes its rows from the map. Drag the tab by its label onto a control: the group moves there, without gaps and in the order of the pars of its operator: bindings that were moved inside the group are back in that order. Rows whose target is missing stay.
- A par added to the operator later is not added to the group: drop the operator again.
- `Follow` auto-maps the current operator of the network editor instead, on the page shown: the auto group. The next selection replaces it; operators without usable custom pars, the surface and its content are skipped.
- The auto group lives in memory: gone with the project or a reload of the extension. Its controls show in blue with a dashed edge; `Automapped` names its operator.
- The tab of the auto group has `Save to map` (its rows become a group of the map) and `Remove`. With `Follow` on, a removed auto group comes back at the next check while its operator is current.
- A row of the map wins over an auto row on its page, by control and by target. The auto row is hidden, not moved, and shows again when the row of the map is cleared.
- `Clear` on an auto control removes that binding; the par gets no control again in this group.
- Auto rows stay where they are when another one is cleared, moved or hidden. A group that is moved is laid out again from its start, in the order of the pars of its operator.
- A par added to the auto-mapped operator gets the next free control after the last row; a removed par frees its control. Both are found by a check 4 times a second (as is the selection for `Follow`): TouchDesigner has no event for either. The check runs only while `Follow` is on or an operator is auto-mapped.

## Screen map and drop

- `view` (inside the COMP; `Open Map`, or any panel that shows it) draws the controls of the profile with label, value, position and color of the current page.
- Click a control: it is selected; the footer shows its target and value. `Clear` removes its live rows on the current page (its rows of that page, or else its every-page rows), or else its auto row.
- Drop a parameter on a control: it is bound on the current page, in place of what is bound there. The pars of a group (`Tint` r, g, b) go to that control and the controls of its kind after it.
- Drop it on the left quarter of a control, or in the gap before it: it is inserted. The bindings from that control on move to the next controls of the kind, up to the first free one. Without a free control nothing happens.
- Drag a bound control onto another one: its binding moves there, by the same two rules (replace, insert). Rows of the map and auto rows both move; a row without a page moves on every page. A row keeps its group.
- Pars of the surface COMP are not bound.
- While a parameter is dragged over the left quarter of a control or the gap before it, a bar on the left of the control marks the insert.
- A point in a gap of the grid counts for the control right of it or below it, so a drag over the map always has a target. After a drop the marks stay until the new bindings arrive (at most 0.6 s).
- During every drag (a parameter, an operator, a bound control, a group tab) the controls the drop would change get a dashed outline, in the color of the binding they would get; controls that would lose their binding are dimmed. The page asks TouchDesigner for this preview: the edit is planned, not applied.
- Every edit (drop, move, clear, group move, save, remove) is a step on the undo stack of TouchDesigner (Ctrl+Z, Ctrl+Y): it brings back the rows of the map and the auto group. Steps from before a reload of the extension do nothing.
- A new row carries the current page number. It replaces the rows of that page that use the same control or target; rows without a page stay, and the page row covers them on its control.
- The page after the last one is empty, to fill by drop. The next-page button of the map and the `Page` par reach it; the device's page buttons stay on pages with rows.
- Every edit is written to `table_map`, and through it to the map file.
- The page is served by a Web Server DAT on 127.0.0.1 only. Its socket needs the key of the session (`Key` on `view`, new on every start), so other local pages cannot send edits.
- `Mapremote` on: the server listens on every network address of the machine. Another machine opens the address of `Mapurl` (`http://<address>:<Mapport>/?key=<Key>`; the key changes with every start). Without the key the page shows `not connected` and no controls. `Mapqr` opens a window with the QR code of `Mapurl` at the cursor, moved so that all of it is on that display (`view/window_qr`; the code: `view/script_qr`, a Script TOP with the OpenCV of TouchDesigner, made on this machine). It does nothing while `Mapurl` is empty. The connection has no TLS: the key and the edits cross the network in plain text, so use it on a trusted network only. The page uses pointer events: drags work with a mouse, a finger and a pen.
- `table_bindings` lists the first binding of each control on every page (`page`, `control`, `target`, `label`, `color`, `group`, `auto`), without values; `table_state` holds the page shown, with values.
- Page and TouchDesigner exchange JSON. [spec/protocol.json](spec/protocol.json) (JSON Schema) defines every message; `core/protocol.py` holds the same shapes as typed dicts, and a test compares the two. The page generates its types from the schema. Examples: `messages` in `spec/vectors.json`.
- To the page: `state` (the page shown, with values, the selection and the status), `bindings` (every page, without values), `hover` / `leave` (a TouchDesigner drag is over a point, or gone), `locate` (which control is at this point: a drop), `changes` (the answer to a preview).
- From the page: `select`, `page`, the edits `clear`, `move` and `group`, `hit` (the answer to `locate`), and `preview` (what would an edit change: one of the edits, or `drop` for the dragged items).
- The page gets the left mouse button of the panel (`panelexec_view`): press, moves while held, release. It does not get hover.
- A drop carries no modifier keys in TouchDesigner, and the page gets no keys: no edit depends on one.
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
control	target	page	mode	min	max	curve	label	color	group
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
| `group` | none | Name of the group of the row |

- Several rows of one control drive several targets; the first one is shown.
- Rows of the map win over auto rows on their pages, by control and by target.
- The header names the columns in this order. A file may lack the columns after `target`: the next edit writes them.

## Behavior

- The parameter owns the value. The session reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`. After an edit elsewhere or a page change, `syncs` returns the positions to send to the device.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Fader: ignored until it is within 0.03 of the parameter's position or crosses it (soft takeover).
- Int, menu, toggle and pulse parameters take whole values (rounded half up); the position inside a step is kept.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- Auto-map: switches on buttons, everything else on encoders, then faders, from the start control on; only controls with feedback, in profile order; overflow goes to the next page.
- Buttons are dimmed to 15 % while their value is at `min`.

## Page of the screen map

`web/`: Vite, TypeScript, Vue 3, Tailwind 4. `view/view.html` is its build, one file with scripts and styles inlined, committed: a project needs no Node.

| Command (in `web/`) | Effect |
|---|---|
| `npm install` | Packages, and `src/protocol.ts` from `spec/protocol.json` |
| `npm run build` | Types, type check, `view/view.html`. TouchDesigner loads the file; pulse `reload` on `view/webrender` |
| `npm run dev` | Dev server on port 5183. Open `http://localhost:5183/view.html?key=<Key of view>`; the socket goes on to TouchDesigner on port 9981 (`Mapport`) |
| `npm run test`, `npm run lint`, `npm run format` | vitest (the messages of the vectors against the schema, drag edits), ESLint, Prettier |

- `src/protocol.ts` is generated (`npm run types`) and not in git.
- Only `src/state/host.ts` talks to the host; a host in the browser replaces it.
- The page owns the geometry: `zones.ts` finds the control at a point in the laid-out cells (`data-control`).
- Colors are theme variables in `src/styles.css`. The look of the cells is scoped CSS in `ControlCell.vue`, a placeholder until the GUI phase.
- The Web Render TOP of TouchDesigner 2025.33230 is Chromium 132.
- TypeScript is pinned to 6: `vue-tsc` 3.3 and `typescript-eslint` 8 do not support 7.
- Reka UI is not installed yet: no component needs one of its primitives. It comes with the first popover or dialog.
- vitest fails with "failed to find the current suite" from a working directory with a lower-case drive letter (`c:\`): run it from `C:\`.

## Code

| Path | Content |
|---|---|
| `core/` | No TouchDesigner. `tables` (tsv rules), `profile` (`Control`), `rows` (`Row`, `parseMap`, `toCells`, `renamed`), `params` (`Param`, `Binding`), `values`, `pages` (`bindings`, `layered`, `shown`), `automap` (`Group`, `lay`, `settled`), `edit` (`assign`, `clear`, `shifted`, `remapped`), `session` (`Session`), `snapshot` (`stateCells`, `snapshot`, `bindingCells`, `bound`), `preview` (`changes`), `protocol` (the messages as typed dicts) |
| `drivers/` | No TouchDesigner. `generic` (any profile, no feedback), `lcxl3` (Launch Control XL 3; notes: [profiles/lcxl3.md](profiles/lcxl3.md)) |
| `comp/` | Parts of `SurfaceExt`. `help` (help texts of the pars), `mapping` (`Mapping`: `table_map`, target pars, `resolve`, `poll`, `state` / `apply`), `edits` (`Edits`: `assign`, `move`, `clear`, `group`, `regroup`, `remove`, `restart`, `release` each return a `Plan` and change nothing; `commit` applies one as an undo step), `plans` (`Plan`, `changed`: what a plan changes on a page), `followed` (`Followed`: the auto group, `offered` pars), `device` (`Device`), `targets` (`find`, `address`, `describe`, `read`, `write`, `bindControls`, `fill`), `pars` (pages `Surface` and `Controls`: sections, enable expressions) |
| `surface.py`, `*_callbacks.py`, `*exec_*.py` | `SurfaceExt` (`Load`, `Bind`, `Receive`, `Flush`, `Turn`; `Map`, `Edits`) and the callbacks of the COMP |
| `view/` | Screen map COMP: `view.py` (`ViewExt`), `clients.py` (the connected pages), `drops.py` (dropped items and the edits of the protocol as plans), `qr.py` (`qrImage`), callbacks, and the page (`view.html`, built from `web/`: do not edit it) |
| `web/` | Source of the page. `src/state/`: `host` (the socket), `map` (snapshot, selection, intents), `preview` (marks of an edit preview), `drag` (drags in the page and from the host), `messages` (dispatch). `src/zones.ts` (drop zones from the layout), `src/edits.ts` (the edit of a drag), `src/components/` (`MapHeader`, `MapGrid`, `ControlCell`, `GroupTab`, `MapFooter`, `UiButton`), `tests/` |
| `profiles/`, `spec/` | Device profiles; `protocol.json` (messages of page and host); `vectors.json`: cases shared with the web port (values, texts, XL3 bytes, auto-map, edits, shifts, snapshot, bindings, preview, messages) |

- A driver is a module with `start`, `stop`, `decode`, `feedback`, `position` and `title`. Messages are tuples of bytes.
- Tests: `tests/test_surface_*.py`.
