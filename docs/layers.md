# Layers

Status: built, not checked live.

More than one mapping per page: a layer is a set of rows laid over the base rows while it is shown.

## Summary

- Layers are numbered from 1, like pages; layer 1 is the base.
- Map rows have a `layer` cell; `-` is layer 1, `shift` a Shift binding.
- A row on a higher layer replaces the base binding of its control; other controls keep theirs (fall through).
- `Layer` of the mapper is the current layer: panel picks and layer steps set it.
- The layer shown: that of the active hold, else the current layer. Device and panel show the same.
- Holds: Shift Layer (`layer.shift`) shows the layer above the current one; `layer.<n>` shows layer `n`.
- Shift bindings are live while Shift Layer is held, on whatever layer it lands.
- A layer change changes no value and writes nothing; edits act on the rows of the layer shown.

## Flow

```mermaid
flowchart TD
  pick[Panel pick] --> current[Current layer]
  step[Layer step] --> current
  current --> shown[Layer shown]
  hold[Held hold] --> shown
  shown --> over[Layer over base]
```

## Numbers

- Layer count: the highest layer a row is on; 1 without rows on other layers. Shift bindings make no layer.
- One past the last layer is a new layer to fill, as the draft page; it is kept once it gets a binding.
- `Layer` (page `Map`): Int from 1; picks and steps reach one past the last layer.
- The last layer goes with its last row; an empty layer below it stays, as an empty page.
- The auto group (Follow) is on layer 1 only; it falls through.

## Shown layer

- One source per part: `Layer` holds the current layer, `Holds` (`core/holds.py`) the holds of the session.
- `Rows.layer()` computes the layer shown from both, on demand: no per-frame work.
- Active hold: the hold pressed last that is still held. Between holds the last press wins.
- Shift Layer: current + 1, up to one past the last layer. `layer.<n>`: layer `n`, any layer.
- A release shows the active hold left, else the current layer.
- Steps (`layer.previous`, `layer.next`): current - 1 / + 1, from 1 to one past the last layer.
- A step while Shift Layer is held moves the current layer: the layer shown moves with it.
- Release after a step: the new current layer.
- Pick on the panel (a number or `+`): sets the current layer and pauses the holds until the next hold event.
- So a pick shows at once, also while a hold is held (a latched Shift); Shift bindings are off while paused.
- Next hold event (a press or release of any hold): the holds count again.
- A step does not end a pause.
- Layer events are no undo step and change no row; the page binds again, like a page turn.
- Page `Perform` drives the same session: a page press of a hold holds, a page press of a step steps.
- `state` carries the layer shown (`layer`) and the layer count (`layers`).

## Binding on a layer

- Per control: its live rows on the layer shown, else its live Shift bindings while shifted, else its base rows.
- Shifted: Shift Layer is the active hold and not paused.
- Page rules hold inside each layer and inside the Shift bindings: a page row replaces its every-page rows.
- Pins hold inside each layer; a layer row covers a pinned base control.
- Soft takeover: a fader bound on the layer waits for pickup of its new target, as on a page turn.
- LEDs and display texts show the bindings of the layer shown.
- Device display at rest, third line: `Layer <n>` on a layer above 1, then the page note (`Layer 2 Empty`).
- Pages count rows of every layer: a layer row on page 3 makes page 3.

## Held buttons

- A press belongs to the bindings it reached (`core/presses.py`).
- A layer change, a shift or a page turn writes nothing for held buttons.
- The physical release acts on the bindings of the press: a momentary one writes its off value there.
- The binding the control has at release gets no release: it never saw a press.
- Target removed from the map while held: the release still writes its off value to the par.
- Toggles act on press only. A release without a recorded press (a new session) writes nothing.
- Holds: each release ends its own hold, whatever the control is bound to by then, in any order.
- Holds live in the session: a new session (profile load) forgets them; `Layer` stays.

## Defaults

- Profile `default` cell: entries separated by spaces; `<target>` on layer 1, `<n>=<target>` on layer `n`.
- `shift=<target>`: a Shift binding (map cell `shift`).
- One entry per layer and control; a fixed kind has none (`-`).
- A new or empty map gets one every-page row per entry, in its layer: real rows of the map.
- `Restore default` binds the defaults of the layer shown; Shift bindings only from the map file.

| XL3 control | Layer 1 | Shift binding |
|---|---|---|
| `shift` | `layer.shift` (Shift Layer) | none |
| `pageup` | `page.previous` | `page.first` |
| `pagedown` | `page.next` | `page.last` |
| `trackleft`, `trackright` | none | `layer.previous`, `layer.next` |
| `solo`, `mute` | none | none |

- New map: 7 rows (3 on layer 1, 4 Shift bindings).

## Panel

- Header: one toggle per layer, numbered from 1. A click sends `layer` (a pick).
- Layer shown: full opacity, rounded outline. Other layers: dimmed (45%), full on hover and focus.
- `+` after the toggles (in `edit`) picks a new layer past the last one; its outline is dashed while shown.
- Toggles are 20 px, 4 px apart: targets 24 px apart. The look per toggle: `lookOf` (`web/src/layers.ts`).
- Cells whose binding falls through are dimmed: base bindings, and Shift bindings while shifted (`layer` 0).
- A drop or bind on a dimmed cell makes a row on the layer shown; it covers the Shift binding there.
- The tab bar offers only actions that change something on the layer shown (`web/src/tools.ts`).
- A dimmed binding: name, `Reset to preset` (its value), `Restore default`; no group part.
- A button's menu binds an action on the layer shown, or with `With Shift` on the Shift layer.

## Edits

- Every edit is one undo step; it changes the rows of the layer shown only.
- Copy takes the rows of the layer shown; paste writes onto the layer shown and keeps other layers.
- A page move or remove renumbers the rows of every layer, Shift bindings included.
- Undo and redo restore the rows; they do not change the layer shown.
- A recall replaces the rows of every layer.

## Not built

- Editing Shift bindings on the panel (no `shift` lens), except an action: menu `With Shift` ([mapping.md](mapping.md#actions)); others in the map file or `table_map`.
- Remove, move or reorder a layer. A `Layers` par with the count.
- A profile `role` column: Shift and the page buttons are known by their defaults only.

## Known behaviour

- A par an operator gets while another layer is shown does not join its group.
- A dimmed binding does not drag (cell or name), and Delete and cut leave it.
- `+` during a hold picks the new layer; the release then shows it, as the current layer.
