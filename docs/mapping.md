# Mapping

You map by dragging: drop a parameter or a whole operator onto a control in the panel, and that knob, fader or button drives it. Every binding is a row of the map, a text file you can read and version. The parameter keeps owning its value; Midimap only translates control positions into writes.

See also: [layers and actions](layers.md), [presets](presets.md), [map file](formats.md).

![The panel in edit mode](screenshots/edit.png)

## What you can do

- Drop one parameter on a control: it binds there, on the current page.
- Drop an operator: all its usable pars are laid out as a group, spilling onto further pages.
- Turn on Follow: the controller always shows the operator you have selected.
- Spread a large map over pages, and pin the controls that should stay put on every page.
- Switch the panel to `perform`: it still drives, and no edit can happen by accident.

## Drops

- A drop on a control replaces what is bound there.
- A drop on the left quarter of a control inserts: later bindings shift to the next free control.
- An operator or a page fills the control it is dropped on and those after it, in parameter order, whatever their kind.
- `Dropinsequence` off: toggles and pulses land on buttons; everything else on encoders, then faders. Follow always maps this way.
- A par group (`Tint` r, g, b) fills the control and the next ones of its kind.
- A refused drop says why in the footer: a pinned control, `perform`, an action on a fader or encoder.

## Groups

![A group selected](screenshots/group.png)

- A dropped operator becomes a group, named by its path; renames of the operator are followed.
- Drag the group name, or drop the operator again, to lay the group out from another control.
- A par the operator gets later joins its group; a par you cleared from it stays out.
- Select bindings with one member of a group, then Group: they join that group, in its color.
- Ungroup keeps the rows; `Remove` deletes them.

### Page groups

- A page group holds the pars of one parameter page of an operator, named `<operator>:<page>`.
- `Dropoperator` chooses what a dropped operator maps: all pars as one group, one group per page, or the page its parameter dialog shows.
- Alt + drop (TouchDesigner only): an operator in another mode (the page shown from `all`, else all pars; with Shift the remaining one); a par as the page it sits on.
- A new par joins the group of its page; a rename of the operator renames its page groups.

## Follow

![The auto group](screenshots/follow.png)

- Follow maps the operator you select (browser: the active folder and those below) as the auto group, blue and dashed.
- It lives in memory only and is replaced by the next selection. `Save to map` makes it a normal group.
- Your own map rows win: an auto row hides where a map row uses its control or target.
- It fills only controls with feedback, and only on layer 1.

## Pages and pins

- A row belongs to one page, or to every page when it has none.
- The page after the last one is an empty draft; it stays once you drop something on it.
- Drag a page to move it, `-` to remove it; the pages after close the gap. Pages change on the panel only.
- A pinned row keeps its control on every page; rows of other pages on that control move away.
- Pinning is refused when no control is free on every page.
- A binding added to a pinned group is pinned too; without room it joins unpinned.
- Pinning a group keeps its controls unless two of its parameters share one across pages.

## Copy and paste

- Ctrl+C copies the selected bindings with the current values of their targets; Ctrl+X also clears them.
- Ctrl+V pastes on the page shown: from the first selected control, or without a selection onto the original controls.
- Pasted rows replace what is there; pinned controls are skipped. Rows beyond the last control are left out.
- The clipboard survives page changes and preset recalls, not an extension reload.

## Undo

- Every map edit, paste, recall, reset and preset delete is one undo step: Ctrl+Z in TouchDesigner, the host's own stack in the browser.
- Moving a value with a control is one undo step per parameter and gesture (writes less than 1 s apart, 3 s at most), while `Undovalues` is on. A pulse or a momentary button makes none.
- Steps from before an extension reload do nothing.

## Keys and gestures

What tooltips and the `?` of the footer do not show:

| Input | Effect |
|---|---|
| Ctrl click, Shift click | Toggle a control; select the range from the last click |
| Delete, Backspace | Clear the selected bindings |
| Right click on a button | [Button menu](layers.md#button-menu) |
| Drag or wheel on a fader or encoder | Drive the parameter; Shift makes it 10 times finer |
| Double click | Reset the control to its preset value |

- A selection dragged onto another control moves there; outlines preview the result.
- In `edit` the panel still drives while `Paneldriveinedit` is on.
- A dimmed cell falls through from another [layer](layers.md); an accent dot differs from the [preset](presets.md).

## How a value reaches a parameter

![Pickup](screenshots/pickup.png)

1. The control sends a position from 0 to 1.
2. The row's curve shapes it, then `min`..`max` scales it; `min` above `max` inverts.
3. Midimap writes the result to the parameter. Nothing is smoothed.

- Soft takeover: a fader is ignored until it reaches or crosses the parameter's value. The white line is the fader; the outline the travel left.
- An encoder the host can set (XL3) simply follows the parameter; an absolute encoder without feedback jumps.
- A button on a menu or int steps to the next value on each press, wrapping.
- A toggle on an encoder switches after `Encodertogglethreshold` steps of the encoder (default 1): on clockwise, off counter-clockwise.
- An int or menu on an encoder moves one value per `Encoderstepthreshold` steps (default 4) and stops at the ends of its range.
- Relative encoders turn without an end; an absolute one is put back to the middle when its travel runs out.
- `Encodersteps` off: the travel of the encoder covers the range of an int or menu, and a toggle switches at the middle.
- A pulse on an encoder and a toggle or pulse on a fader switch when the control crosses the middle.
- Parameters driven by an expression or an export are never written.
