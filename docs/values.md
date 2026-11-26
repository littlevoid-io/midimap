# Values

Adjust parameters from the panel: a cell acts like its control on the device.

## Modes

- One mode for the mapper, held by the host, shared by every page.
- Held in par `Panelmode` of `mapper` (menu `edit`, `perform`); `switch` sets it; `state` carries it.
- `Edit` (default): change the mapping: select, drag, drop, tab bar. `panel` ignores `drive` then, unless `Paneldriveinedit`.
- `Perform`: use the controls; a cell sends `drive`.
- `Perform` turns off selection, drags, tab bar, Delete, page add and remove.
- The toggle shows the two modes as icons (`IconButton`), no text.
- Help text: the `label` of each icon, its tooltip (`PanelTooltip`) and `aria-label`.
- The `?` toggle (`names`) shows control names, status and the footer help line, not icon labels.

## Drive in Edit

- Par `Paneldriveinedit` (`Drive in Edit`, default on); `state` carries it as `editDrive`.
- In `Edit` three hit areas drive: button LED (or printed icon), fader track, encoder arc.
- Hit area: the shape grown by `PAD` px (4), a constant of each drive component.
- A press there drives as in `Perform`: no selection, cell drag or rectangle.
- Wheel and double click work there too; elsewhere the cell keeps its `Edit` gestures.
- Unbound cells have no hit area. Off: no hit areas; `panel` ignores `drive` in `Edit`.
- The cursor of the gesture shows over the hit area only.
- Over the hit area the cell shows the value hover, not the cell hover ([panel](panel.md#hover)).
- The panel shows no drive cursor (`move`, `ns-resize`): the value hover is the only sign there.
- A drag goes on beyond the panel: in `Edit` the host also sends `pointer` while held.

## Write path

```mermaid
flowchart TD
  page[Page cell] --> ses[Session]
  dev[Device] --> ses
  ses --> apply[Apply]
  other[Reset, recall] --> apply
  apply --> par[Target pars]
```

- `Host.apply(results: list[Write | Action]) -> list[str]`: the one write entry.
- Callers: device input, page input, `Host.act`, preset recall and reset ([presets.md](presets.md)), paste.
- Values in par units: number, menu index, toggle 0/1; a pulse fires above 0.
- Targets come from `Map.targets`: targets of the current map only.
- Missing targets and pars driven by an expression or export are skipped and returned.
- Actions run through `Undo.commit(Pages.act)`.
- Only buttons carry actions: an action row on an encoder or fader binds nothing ([formats](formats.md)).
- One `Flush` per call. No undo step, no gate on device readiness.

## Page input

- Message `{type: 'drive', control, value}` (typed dict `Drive`): a control input from the page.
- `value`: a position 0..1; a button sends 1 on press, 0 on release.
- A page `drive` -> `Host.drive(control, value)` -> `Session.drive` -> `Host.apply`; no device needed.
- Handled like device input, through every binding of the control (`core/drive.py`, shared with `input`).
- `Session.drive` records no hardware position (`_physical`) and skips soft takeover.
- The device position stays known: a far fader then waits for pickup.
- A driven hold (`layer.<n>`, `layer.shift`) holds its layer like a device press ([layers.md](layers.md#shown-layer)).
- The page sends positions, not values: value math stays in Core.
- No local value: the cell draws host state.
- Vectors: `session` steps `input` (device) or `drive` (page).

## Rate

- The page sends one message per frame per pointer; the host applies each, no coalescing.
- Core cost per drive with snapshot: 0.67 ms (CPython, XL3, every control bound).
- In TouchDesigner: 0.7 ms per `drive`; per frame also one `Flush` (0.56 ms), one `Send` (1.2 ms).

## Undo

- Live value writes (device, page) are no undo steps.
- Preset recall, reset and delete are one undo step each; other preset actions are none.
- A paste is one undo step with its values ([mapping](mapping.md#copy-and-paste)).
- `Plan` carries `values` (before, after) and the current preset: shared by recall, reset and paste.

## Fine adjustment

- Shift: x0.1 for a drag and a wheel step; it refines a gesture and selects no edit.
- The page gets Shift in a browser, and from the panel through `PanelExt.Mouse` (`keys`).
- Touch has no fine mode.

## Interaction rules

- One component per control kind holds its gesture and constants: `web/src/components/perform`.
- Fader and encoder share `Gesture` (`perform/gesture.ts`); maths in `web/src/gestures.ts`.
- `web/src/state/drive.ts` only sends `drive`.
- Fader: vertical drag from the press point; no jump on tap.
- Encoder: vertical and horizontal drag; up or right is more.
- Travel: fader track height; encoder 200 px.
- Wheel over a fader or encoder: one step per notch (0.01; an int or menu: one value).
- Notches faster than the host answers (250 ms) count from the notch before.
- Double click (two presses within 400 ms): `act` `reset` of the control, the preset value.
- A drag that moved is no first press of a double click.
- A drag goes on outside the panel while the left button is held ([protocol](protocol.md#panel-input)).
- Button: 1 on pointerdown, 0 on release; `Session` handles toggle, menu, action.
- A release acts on the bindings of its press, also after a page turn ([layers.md](layers.md#held-buttons)).
- Touch: `touch-action: none`; two fingers drive two cells.
- Pointer capture: moves outside the cell keep driving it, also in the Web Render TOP.

## Device

- LEDs and display text follow a page write; encoders get their new positions.
- Faders show pickup until they cross the new value.

## Use cases

Drag a fader cell while the hardware fader is elsewhere:

```mermaid
sequenceDiagram
  Page->>Host: drive s1 0.7
  Host-->>Page: state, pickup on
  Device->>Host: fader moves
  Host->>Host: no write until crossed
```

Press a toggle button cell:

```mermaid
sequenceDiagram
  Page->>Host: drive b1 1
  Host->>Device: LED update
  Page->>Host: drive b1 0
```

Drag an encoder cell; the device follows:

```mermaid
sequenceDiagram
  Page->>Host: drive k1 0.35
  Host->>Device: encoder position
  Device->>Host: turn continues there
```
