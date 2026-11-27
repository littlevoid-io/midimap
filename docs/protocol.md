# Protocol

Messages of page and host, the panel server and panel input.

## Schema

- [spec/protocol.json](../spec/protocol.json) (JSON Schema, draft 2020-12) defines every message.
- `core/protocol.py` holds the same shapes as typed dicts; a test compares the two.
- The page generates its types from the schema (`src/protocol.ts`).
- Examples: [spec/vectors/messages.json](../spec/vectors/messages.json).
- A new action is a value of `action`, a new property a key of `properties`.

## To the page

| Message | Content |
|---|---|
| `state` | The page shown, with values, the selection, the status, the device, `mode`, `editDrive`, `positions`, `draft`, `presets`, `preset`, `differs`, `note`, `layer`, `layers`, `actions`, `shifts` |
| `bindings` | Every page, without values; `unsorted`, `restorable`, `unpinnable` |
| `hover`, `leave` | A TouchDesigner drag is over a point, or gone |
| `locate` | Which control is at this point: a drop |
| `changes` | Answer to a preview, with a `note` for the footer; `refused`: the edit changes nothing |
| `keys` | Ctrl and Shift held over the panel; to the panel's page only |
| `pointer` | The cursor of a held drag, also beyond the panel; to the panel's page only |
| `building` | `Rebuildpanel` runs |

- `unsorted`: groups a sort would change (`core/hints.py`).
- `restorable`: controls a restore would change, from `Edits.restore` plans (`core/hints.py`).
- `unpinnable`: groups of the map whose pin does not fit, from `Pins.group` plans (`core/hints.py`).
- `pinned` of a control in `state` marks a pinned binding.
- `changed`, `warning` of a control in `state`: preset marks of the page shown.
- `state` and `bindings`: at most once each per host frame, at its end (`core/tells.py`).
- `state` is sent when its content changed, or after an event that asks for it (below).
- `bindings` is sent when the bindings table changed.
- In `state`: what changes with values, a recall (a `Host.apply`) or a par of `midimap`.
- So `state` carries `mode`, `presets`, `preset`, `differs`, `note`, `changed` and `warning`.
- `presets`: the named presets, sorted; with every `state`, so the list never lags the current preset.
- The preset folder is listed again for each `state`.
- `preset` empty: the live state; the page shows it as `Live`.
- `status`: the device status, or a table note, with the note of another host ([device](device.md#another-host)).
- `note`: the last preset note (empty: none).
- The host sends `state` after each preset file action and after a project save.
- Also after device input, a page `drive` or a poll that changed `presets`, `preset`, `differs` or `note`.
- `mode`: par `Panelmode` of `midimap`. Preset fields: `core/presetrequests.py`.
- `editDrive`: par `Paneldriveinedit` of `midimap`; the page shows its `Edit` hit areas only while on.
- `positions`: par `Panelhardwarepositions` of `midimap`; encoders and faders show device position and pickup travel.
- `draft`: the page shown is past the last page with rows; pinned rows do not count.
- `layer`: the layer shown, from 1: the active hold's, else `Layer` (the current layer); `layers`: the layer count.
- `layer` of a control: the layer of its binding, 0 a Shift binding; a layer 1 or Shift binding on another layer falls through.
- `actions`: what a button's menu offers, `{target, label, source}`: built-in by section, then the flagged pulses of the sources ([mapping](mapping.md#actions)).

## From the page

| Message | Content |
|---|---|
| `select` | Names every selected control |
| `page` | Any `step`; the overview jumps |
| `hit` | Answer to `locate` |
| `preview` | What an edit would change; or `drop` for dragged items |
| `open` | Parameter dialogs of a target's operators; not an edit |
| `act` | An action on a target |
| `update` | Properties of the rows of a target; the name of a preset |
| `drive` | A control input: `value` a position 0..1; a button 1 pressed, 0 released |
| `switch` | Sets the mode of midimap: `edit` or `perform` |
| `layer` | A pick: sets `Layer` of the midimap COMP (from 1 to one past `layers`), pauses holds until the next hold event |

- `act` actions: `move`, `remove`, `sort`, `keep`, `group`, `ungroup`, `add`, `restore`, `recall`, `reset`, `save`, `copy`, `paste`.
- `copy` of a control or the selection: the host keeps rows and values; no edit, never previewed.
- `paste` of the selection: from its first control, or in place without one ([mapping](mapping.md#copy-and-paste)).
- A paste by key: the page sends a `preview` first, for its refusal note only, then the `act`.
- `keep` saves the auto group; `remove` of a page: any page.
- `move` of a page: to the place `page` of `act` (its new number); `page` is 0 for other actions.
- A page move needs both numbers on pages with rows; the draft does not move.
- No page `add`: `+` sends `page` with the step to the draft.
- Preset `add`: a copy under the next free number ([naming](presets.md#naming)); of `name` empty (live state): a new preset from midimap.
- Preset `remove`: deletes `name`, one undo step; the current one returns to the live state.
- Preset `recall` of `name` empty: the live state.
- `reset` of the preset: map and values; of a control, selection, group or auto group: values only.
- `update` properties: `color`, `group` (new name), `pin`, `curve`, `name` (new preset name), `action` with `shift`.
- `action` on a `control`: binds it on every page of the layer shown (`shift`: of the Shift layer; `""` removes); previewable; refusals as a drop.
- `pin` true pins; false moves rows onto the page shown.
- `switch` sets `Panelmode` and sends `state`; `drive` reaches `Host.drive` in `perform`, in `edit` only with `Paneldriveinedit` on.

## Targets

| Kind | Name |
|---|---|
| `control` | The binding of that control |
| `selection` | The selected controls' bindings; the host holds the selection |
| `group` | A group of the map |
| `auto` | The auto group |
| `page` | The page numbered `name` |
| `preset` | The preset `name` (empty: the live state); `reset`, `save`, `update`: the current one |

- A target without the action does nothing.

## Panel server

- A Web Server DAT serves the page on 127.0.0.1 only.
- Page and socket need the key: `Panelkey` of the midimap COMP, saved with the project.
- `Panelkeyrequired` off: no key is needed; every machine that reaches the port drives the panel.
- A change of `Panelkey` or `Panelkeyrequired` closes every socket; a page with the key connects again.
- Sockets run the web link ([README](../src/midimap/weblink/README.md)): hello, welcome, then the messages above.
- Link messages (`link.*`) are not in `spec/protocol.json`; the key never appears in them.
- A page reconnects with backoff: 1 s, growing 1.5 times per try, up to 10 s.
- A welcomed page makes the host send `bindings` and `state` to every page (`Tells.publish`).
- The page in `webrender` claims the role `panel`: it alone gets `pointer` and `keys` and sets the cursor.
- Key check: `hmac.compare_digest`.
- No or wrong key: 403. Path other than `/`: 404.
- Method other than GET: 405 (`Allow: GET`). Built page missing: 500.
- Error page `panel/error.html`: no scripts, no echo of the request, `Cache-Control: no-store`.
- `Panelactive` off stops the server and the Web Render TOP browser.
- The Web Render TOP cooks only while shown and while the page changes.

### Port

- `Panelport` (default 9981) is checked before the server starts: `PanelExt.Claim` (`panel/port.py`).
- A port another program serves on this machine: `Panelport` moves up to the first free one of 20.
- Why: a Web Server DAT on a served port shows no error and takes the port from the other server.
- `webserver` is active with `Panelactive` and `PanelExt.Serving`, which `Claim` sets.
- `Claim` runs at the start, when the panel opens and when `Panelactive` changes; not when `Panelport` is typed.

## Other machines

- `Panelnetworkaccess` on: the server listens on every network address.
- Open `Panelurl`: `http://<address>:<Panelport>/?key=<Panelkey>`; without the query while `Panelkeyrequired` is off.
- `Panelshowqrcode` opens a QR code window of `Panelurl` at the cursor, fully on its display.
- Below the code (`panel/panel_qr`): `Panelurl` as a link to the default browser, `Copy` to the clipboard.
- The QR code is drawn on this machine (`panel/script_qr`, OpenCV of TouchDesigner).
- The image holds the code only; `panel_qr` gives it its quiet zone (`Pad`) and sizes itself and `window_qr` to it.
- `Panelshowqrcode` does nothing while `Panelurl` is empty.
- No TLS: key and edits cross the network in plain text; trusted networks only.
- Pointer events: drags work with mouse, finger and pen.

## Panel input

- `panelexec_panel` -> `PanelExt.Mouse` (`panel/mouse.py`) passes mouse moves, left press and release.
- Panel values watched: `lselect rselect inside insideu insidev u v wheel dragrollu dragrollv screenw screenh`.
- A right press inside: `interactMouse(rightClick=1)` at `insideu`, `insidev` (`Mouse.menu`); the page opens the menu on `contextmenu`.
- `screenw`, `screenh` go to `PanelExt.View` ([size](panel.md#size)), the others to the mouse.
- A change of `inside` also stores the place of the window ([window](panel.md#window)).
- `ctrl`, `shift` are read with each move, not watched: a key change shows with the next move.
- Wheel sign: `interactMouse(wheel=1)` reaches the page as a turn up (more).
- Edit: moves go to `interactMouse` at `insideu`, `insidev` (held at the panel edge).
- Left held: moves also go as `pointer` (`u`, `v`, beyond 0..1 outside).
- Perform, left held: moves go as `pointer` only, not to `interactMouse`.
- Edit: a drive drag takes `pointer` once one arrives; cell drags and the rectangle take mouse events.
- Perform release: `interactMouse` releases at the press point, so the page sees no move first.
- `state/pointer.ts` hands `pointer` to the mouse drag (`perform/gesture.ts`).
- Wheel: panel value `wheel` -> `interactMouse(wheel=)` at the last mouse point; the page reads `wheel` events.
- Double click: the page counts two `pointerdown`s; `interactMouse` is not asked for one.
- A cursor outside the panel without a button goes to the top-left pixel of the page.
- A drop carries no modifier keys in TouchDesigner.
- Drag position: panel values `dragrollu` / `dragrollv`; drop callbacks say what is dragged.
