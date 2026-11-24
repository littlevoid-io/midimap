# Layers

Status: built 2026-11-24; not checked in TouchDesigner or on the XL3. Open questions: [plan](../PLAN.md#open-questions).

More than one mapping per page: a layer is a set of rows laid over the base rows while it is shown.

## Summary

- Map rows have a `layer` cell; `-` is the base layer.
- A layer row replaces the base binding of its control; other controls keep theirs (fall through).
- `layer.<name>` is an action: it holds layer `<name>` while its button is pressed.
- `page.first` and `page.last` are actions like `page.next`; nothing about Shift is in code.
- The profile declares defaults per layer in its `default` cell: `page.previous shift=page.first`.
- `Layer` of the mapper picks a layer; a held layer wins while held. Device and panel show the same.
- Edits, drops, groups, sort, pins and restore act on the rows of the layer shown.
- Presets and the map file hold the rows of every layer.

## Flow

```mermaid
flowchart TD
  press[Button held] --> held[Layer held]
  pick[Panel toggle] --> shown[Layer shown]
  held --> shown
  shown --> over[Layer over base]
  over --> device[Device feedback]
  over --> panel[Panel cells]
```

## Layers

- Named layers: those of the profile defaults, then those the map names (`layer` cells, `layer.<name>` targets), then the picked one.
- A new layer starts by typing its name into `Layer`, or by a map row that names it.
- No limit on their number: a layer exists while something names it.
- Layer names: any text without a tab or `:`; in a profile `default` cell no space and no `=`.
- The auto group (Follow) is on the base layer only.

## Shown layer

- Shown layer: the layer held at the device, else `Layer` (page `Map`; empty: the base layer).
- Held: the control pressed last that holds a layer; its release shows the one held before it.
- A release of a holding control ends its hold, whatever its binding on the layer shown.
- A hold is no undo step and changes no row; it binds the page again, like a page turn.
- Page `Perform` drives the same session: a page press of a hold button holds the layer.
- `Layer` and the held layer reach the panel in `state` (`layer`, `held`, `layers`).

## Binding on a layer

- Per control: the live rows of the layer on the page, else the live base rows (manual, auto).
- Page rules hold inside each layer: a page row replaces its every-page rows of that layer.
- Pins hold inside each layer; a layer row covers a pinned base control.
- Soft takeover: a fader bound on the layer waits for pickup of its new target, as on a page turn.
- A fader without a layer row keeps its base binding: no pickup, no jump.
- LEDs and display texts show the bindings of the layer shown; others keep the base look.
- Device display at rest: third line is the layer name, then the page note (`shift Empty`).
- Pages count rows of every layer: a layer row on page 3 makes page 3.

## Defaults

- Profile `default` cell: entries separated by spaces; `<target>` for the base, `<layer>=<target>` for a layer.
- A new or empty map gets one every-page row per entry, in its layer.
- Every-page rows reach every page, the draft and empty pages included, until replaced or cleared.
- `Restore default` binds the defaults of the layer shown.
- XL3: `shift` holds `shift`; `solo`, `mute` hold `solo`, `mute`; page buttons as below.

| Control | Base | Layer `shift` |
|---|---|---|
| `pageup` | `page.previous` | `page.first` |
| `pagedown` | `page.next` | `page.last` |
| `shift` | `layer.shift` | falls through |

## Panel

- Header: one toggle per named layer; none pressed is the base layer. A click sends `layer`.
- A click on the pressed toggle shows the base layer.
- The held layer marks its toggle; it is the layer shown while held.
- Cells whose binding falls through from the base are dimmed on a layer.
- A drop on a dimmed cell makes a layer row; clear, move and color of it change nothing.
- Page maps show the bindings of the layer shown.

## Edits

- Every edit is one undo step, as before; it changes the rows of the layer shown only.
- A page move or remove renumbers the rows of every layer.
- Undo and redo restore the rows; they do not change the layer shown.
- A recall replaces the rows of every layer.

## Known behaviour

- A button held across a layer change releases into the binding of the new layer: a momentary target stays on.
- A par an operator gets while another layer is shown does not join its group.
- `Open parameters` on a dimmed cell opens nothing: it acts on the layer shown.
