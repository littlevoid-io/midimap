# Known behaviour

Intended or accepted behaviour that can surprise, and known issues. Rules: [mapping.md](mapping.md).

## Undo

- Undo steps sit between the other steps of TouchDesigner's stack (parameter edits, MCP calls).
- Ctrl+Z undoes whatever is on top.
- A par that joins a group is an undo step of its own; an undo removes it for good.
- An undo of a page edit shows the page from before; any other undo leaves the page.

## Moves and drags

- A move of a row without a page moves it on every page.
- Such a move can land on a control that is bound on another page.
- A drag forward leaves the source control empty: no list reorder closes the gap.
- A selection moves onto the kind of its target control: mixed kinds land on one kind.
- Bindings beyond the last control of that kind stay where they are.
- A row that moves into a group keeps its color.

## Groups

- `Remove` on a group deletes its rows, also those the map had before the operator was dropped.
- A new group from a selection gets one color for its rows; its name is `group<n>` until renamed.
- A sort or move of a group made from a selection needs the pars of its rows.
- Sort and a group move give rows without a page the page shown.
- Sort starts at the first control the group has on its earliest page.
- A group that spans pages is laid out again from there.
- A color set on a control with only an auto row does nothing; the bar offers no color there.
- On a page with its own row for a target, an every-page row of it on another control stays live.
- Both controls then drive the target.
- Pars added while the extension was not running do not join their group.

## Pages and pins

- Removing the only page deletes its page rows.
- A group spanning pages can end with its pages out of order; a later sort starts from its earliest page.
- A group moved to another page by a pin keeps its controls where they are free: it can end with gaps.
- Removing a page keeps pinned rows.
- A dropped par that is pinned elsewhere gets a page row too: both controls drive it.

## Device and timeline

- No device and a paused timeline: a `Load` (profile, driver, `Mapfile`) shows only after play.
- Cause: `Load` binds through `Host.start` one frame later while the device is not ready.
- A delayed `run` does not fire while the timeline is paused. A map edit binds at once.
- A rename of a target owner shows no error and rebuilds no extension.
- XL3 display: a long preset name is cropped.

## Layers

- A par an operator gets while another layer is shown does not join its group.
- A dimmed binding does not drag (cell or name), and Delete and cut leave it.
- `+` during a hold picks the new layer; the release then shows it, as the current layer.

## Known issues

- Windows MIDI Services (Windows 11) can rename ports by naming mode: a stored `Inport` / `Outport` goes stale; empty ports are found by name.
- loopMIDI ports can be missing under Windows MIDI Services ([known issues](https://devblogs.microsoft.com/windows-music-dev/windows-midi-services-rollout-known-issues-and-workarounds)).
