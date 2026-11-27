# Values

Value math of a binding and the one write path to target parameters, from the device and the page. Panel gestures: [perform.md](perform.md).

## Value math

- The parameter owns the value; `Session` reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Relative or absolute: per encoder by the driver; generic: profile `encoding`, else the table's `encoder`.
- After an edit elsewhere or a page change, `syncs` returns encoder positions to send; only while ready.
- Each rebind (start, answer, reconnect) and `relight` sends every encoder position again (`Session.forget`).
- Fader: ignored until within 0.03 of the parameter's position, or crossing it (soft takeover, `pickup`).
- `physical`: where each control is at the device; unknown until it sent a position.
- An absolute encoder without position feedback has no soft takeover: it jumps.
- Int, menu, toggle, pulse take whole values, rounded half up; the position inside a step is kept.
- Button on a menu or int (`range`): each press steps on, wrapping; release does nothing.
- Switch (toggle, pulse, momentary) on an encoder or fader: on from the middle (0.5) up.
- It writes only when the control crosses the middle: a pulse fires once per rise; no soft takeover.
- A pulse or momentary keeps its control's position; a toggle set elsewhere moves its encoder to 0 or 1.
- Position of a value (`toPosition`): bisection down to neighbouring floats; the nearer one wins.
- A value a position produced maps back to a position of the same value (positions from 2^-12 up).
- A tick up, then down, returns to the start value, up to one float rounding of the tick sum.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- Curves act on floats, ints and menus on encoders and faders; a button's curve does nothing.
- LEDs: [device](feedback.md#led-levels).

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
- One `Flush` per call. No undo step, no gate on device readiness.

## Page input

- Message `drive` (`control`, `value`): a control input from the page ([protocol](protocol.md#from-the-page)).
- `value`: a position 0..1; a button sends 1 on press, 0 on release.
- `Host.drive(control, value)` -> `Session.drive` -> `Host.apply`; no device needed.
- Handled like device input, through every binding of the control (`core/drive.py`).
- `Session.drive` records no hardware position and skips soft takeover.
- The device position stays known: a far fader then waits for pickup.
- A driven hold (`layer.<n>`, `layer.shift`) holds its layer like a device press ([layers](layers.md#shown-layer)).
- The page sends positions, not values: value math stays in `core`. The cell draws host state.
- LEDs and display text follow a page write; encoders get their new positions.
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
