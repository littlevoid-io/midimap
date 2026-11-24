# Layers

Status: built, not checked live.

More than one mapping per page: a layer is a set of rows laid over the base rows while it is shown.

## Summary

- Layers are numbered from 1, like pages; layer 1 is the base.
- Map rows have a `layer` cell; `-` is layer 1.
- A row on a higher layer replaces the base binding of its control; other controls keep theirs (fall through).
- `layer.<n>` is an action: its press shows layer `n`, its release the layer still held, else 1.
- The profile declares defaults per layer in its `default` cell: `page.previous 2=page.first`.
- `Layer` of the mapper is the layer shown; the last layer event sets it. Device and panel show the same.
- A layer change gives access to that layer's bindings; it changes no value and writes nothing.
- Edits act on the rows of the layer shown; presets and the map file hold every layer.

## Flow

```mermaid
flowchart TD
  hold[Hold press or release] --> shown[Layer par]
  pick[Panel toggle] --> shown
  shown --> over[Layer over base]
  over --> device[Device feedback]
  over --> panel[Panel cells]
```

## Numbers

- Layer count: the highest layer a row is on; 1 without rows on other layers.
- One past the last layer is a new layer to fill, as the draft page; it is kept once it gets a binding.
- `Layer` (page `Map`): Int from 1; a pick reaches one past the last layer, a hold any layer.
- The last layer goes with its last row; an empty layer below it stays, as an empty page.
- The auto group (Follow) is on layer 1 only; it falls through.

## Shown layer

- `Layer` is the one source: the last layer event wins.
- Layer events: a pick on the panel (a number or `+`), a hold press, a hold release.
- Pick: shows that layer at once, also while a hold is active (a latched Shift).
- Hold press: shows its layer. Hold release: the layer of the hold pressed last still held, else 1.
- A release ends a panel pick too: after it the device decides again.
- A release of a holding control ends its hold, whatever its binding on the layer shown.
- Device events: `Session` returns `Shown(layer)` (`Presses`); `Apply` writes it to `Layer`.
- Next/previous layer actions would plug in there: one more `Shown` from `Session._acted`.
- A layer event is no undo step and changes no row; it binds the page again, like a page turn.
- Page `Perform` drives the same session: a page press of a hold button shows its layer.
- `Layer` and the layer count reach the panel in `state` (`layer`, `layers`).

## Binding on a layer

- Per control: the live rows of the layer on the page, else the live base rows (manual, auto).
- Page rules hold inside each layer: a page row replaces its every-page rows of that layer.
- Pins hold inside each layer; a layer row covers a pinned base control.
- Soft takeover: a fader bound on the layer waits for pickup of its new target, as on a page turn.
- A fader without a layer row keeps its base binding: no pickup, no jump.
- LEDs and display texts show the bindings of the layer shown.
- Device display at rest, third line: `Layer <n>` on a layer above 1, then the page note (`Layer 2 Empty`).
- Pages count rows of every layer: a layer row on page 3 makes page 3.

## Held buttons

- A press belongs to the bindings it reached (`core/presses.py`).
- A layer change or a page turn writes nothing for held buttons.
- The physical release acts on the bindings of the press: a momentary one writes its off value there.
- The binding the control has at release gets no release: it never saw a press.
- Fall-through or new binding: the same rule; the next press acts on the binding then live.
- Target removed from the map while held: the release write is skipped; the par keeps its pressed value.
- Toggles act on press only: a release writes nothing.
- A release without a recorded press (a new session) writes nothing.
- Hold buttons (`layer.<n>`): each release ends its own hold, in any order.
- Holds live in the session: a new session (profile load) forgets them; `Layer` stays.

## Defaults

- Profile `default` cell: entries separated by spaces; `<target>` on layer 1, `<n>=<target>` on layer `n`.
- One entry per layer and control; a fixed kind has none (`-`).
- A new or empty map gets one every-page row per entry, in its layer: real rows of the map.
- Every-page rows reach every page, the draft and empty pages included, until replaced or cleared.
- `Restore default` binds the defaults of the layer shown.

| XL3 control | Layer 1 | Layer 2 |
|---|---|---|
| `shift` | `layer.2` | falls through |
| `pageup` | `page.previous` | `page.first` |
| `pagedown` | `page.next` | `page.last` |
| `trackleft`, `trackright` | none | none |
| `solo`, `mute` | none | none |

- New map: 5 rows (3 on layer 1, 2 on layer 2).

## Panel

- Header: one toggle per layer, numbered from 1. A click sends `layer`.
- Layer shown: full opacity, rounded outline. Other layers: dimmed (45%), full on hover and focus.
- `+` after the toggles (in `edit`) shows a new layer past the last one; its outline is dashed while shown.
- Toggles are 20 px, 4 px apart: targets 24 px apart.
- The look per toggle: `lookOf` (`web/src/layers.ts`).
- Cells whose binding falls through from layer 1 are dimmed.
- A drop or bind on a dimmed cell makes a row on the layer shown.
- The tab bar offers only actions that change something on the layer shown (`web/src/tools.ts`).
- A dimmed binding: name, `Reset to preset` (its value), `Restore default`; no group part.
- Page maps show the bindings of the layer shown.

## Edits

- Every edit is one undo step, as before; it changes the rows of the layer shown only.
- A page move or remove renumbers the rows of every layer.
- Undo and redo restore the rows; they do not change the layer shown.
- A recall replaces the rows of every layer.

## Not built

- Remove, move or reorder a layer.
- A `Layers` par with the count.
- A profile `role` column: Shift and the page buttons are known by their defaults only.

## Known behaviour

- A par an operator gets while another layer is shown does not join its group.
- A dimmed binding's name still drags; the move changes nothing on the layer shown.
