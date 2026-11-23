# Protocol

Messages of page and host, the map server and panel input.

## Schema

- [spec/protocol.json](../spec/protocol.json) (JSON Schema, draft 2020-12) defines every message.
- `core/protocol.py` holds the same shapes as typed dicts; a test compares the two.
- The page generates its types from the schema (`src/protocol.ts`).
- Examples: `messages` in [spec/vectors.json](../spec/vectors.json).
- A new action is a value of `action`, a new property a key of `properties`.

## To the page

| Message | Content |
|---|---|
| `state` | The page shown, with values, the selection, the status, the device, `mode`, `editDrive`, `positions`, `draft`, `presets`, `preset`, `differs`, `note` |
| `bindings` | Every page, without values; `unsorted`, `restorable`, `unpinnable` |
| `hover`, `leave` | A TouchDesigner drag is over a point, or gone |
| `locate` | Which control is at this point: a drop |
| `changes` | Answer to a preview, with a `note` for the footer; `refused`: the edit changes nothing |
| `keys` | Ctrl and Shift held over the panel |
| `pointer` | The cursor of a held drag, also beyond the panel |
| `building` | `Maprebuild` runs |

- `unsorted`: groups a sort would change (`view/sorts.py`).
- `restorable`: controls a restore would change, from `Edits.restore` plans (`view/restores.py`).
- `unpinnable`: groups of the map whose pin does not fit, from `Pins.group` plans (`view/pins.py`).
- `pinned` of a control in `state` marks a pinned binding.
- `changed`, `warning` of a control in `state`: preset marks of the page shown.
- In `state` (every `Flush`): what changes with values, a recall (an `Apply`) or a par of `surface`.
- So `state` carries `mode`, `presets`, `preset`, `differs`, `note`, `changed` and `warning`.
- `presets`: the named presets, sorted; with every `state`, so the list never lags the current preset.
- The preset folder is listed again for each `state`.
- `preset` empty: the live state; the page shows it as `Live`.
- `status`: the device status only; `note`: the last preset note (empty: none).
- The host sends `state` after each preset file action and after a project save.
- Also after device input, a page `drive` or a poll that changed `presets`, `preset`, `differs` or `note`.
- `mode`: par `Mode` of `surface`. Preset fields: `view/presets.py`.
- `editDrive`: par `Editdrive` of `surface`; the page shows its `Edit` hit areas only while on.
- `positions`: par `Showhardwarepositions` of `surface`; encoders and faders show device position and pickup travel.
- `draft`: the page shown is past the last page with rows; pinned rows do not count.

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
| `switch` | Sets the mode of the surface: `edit` or `perform` |

- `act` actions: `move`, `remove`, `sort`, `keep`, `group`, `ungroup`, `add`, `restore`, `recall`, `reset`, `save`.
- `keep` saves the auto group; `add` adds a page after a page.
- Preset `add`: a copy under the next free number ([naming](presets.md#naming)); of `name` empty (live state): a new preset from the surface.
- Preset `remove`: deletes `name`, one undo step; the current one returns to the live state.
- Preset `recall` of `name` empty: the live state.
- `reset` of the preset: map and values; of a control, selection, group or auto group: values only.
- `update` properties: `color`, `group` (new name), `pin`, `curve`, `name` (new preset name).
- `pin` true pins; false moves rows onto the page shown.
- `switch` sets `Mode`; `drive` reaches `SurfaceExt.Drive` in `perform`, in `edit` only with `Editdrive` on.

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

## Map server

- A Web Server DAT serves the page on 127.0.0.1 only.
- Page and socket need the key: `Mapkey` of the surface, saved with the project.
- `Mapkeyed` off: no key is needed; every machine that reaches the port drives the map.
- A change of `Mapkey` or `Mapkeyed` closes every socket; a page with the key connects again.
- Key check: `hmac.compare_digest`.
- No or wrong key: 403. Path other than `/`: 404.
- Method other than GET: 405 (`Allow: GET`). Built page missing: 500.
- Error page `view/error.html`: no scripts, no echo of the request, `Cache-Control: no-store`.
- `Map` off stops the server and the Web Render TOP browser.
- The Web Render TOP cooks only while shown and while the page changes.

## Other machines

- `Mapremote` on: the server listens on every network address.
- Open `Mapurl`: `http://<address>:<Mapport>/?key=<Mapkey>`; without the query while `Mapkeyed` is off.
- `Mapqr` opens a QR code window of `Mapurl` at the cursor, fully on its display.
- Below the code (`view/panel_qr`): `Mapurl` as a link to the default browser, `Copy` to the clipboard.
- The QR code is drawn on this machine (`view/script_qr`, OpenCV of TouchDesigner).
- The image holds the code only; `panel_qr` gives it its quiet zone (`Pad`) and sizes itself and `window_qr` to it.
- `Mapqr` does nothing while `Mapurl` is empty.
- No TLS: key and edits cross the network in plain text; trusted networks only.
- Pointer events: drags work with mouse, finger and pen.

## Panel input

- `panelexec_view` -> `ViewExt.Panel` (`view/panel.py`) passes mouse moves, left press and release.
- Panel values watched: `lselect inside insideu insidev u v wheel dragrollu dragrollv`.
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
