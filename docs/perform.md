# Perform

Panel modes and the gestures that drive parameters from the panel: a cell acts like its control on the device. Write path: [values.md](values.md).

## Modes

The panel in `perform`: no selection, plate or tab bar:

![The panel in perform mode](screenshots/perform.png)

- One mode for midimap, held by the host, shared by every page.
- Held in `Panelmode` (`edit`, `perform`); the page sends `switch`; `state` carries `mode`.
- `edit` (default): change the mapping: select, drag, drop, tab bar.
- `perform`: use the controls; a cell sends `drive`.
- `perform` hides selection, plate, tab bar, page add and remove; Delete and drags do nothing.
- In `perform` drops bind nothing, Ctrl+C copies nothing, Ctrl+V is refused with a footer note.
- The mode toggle (`ModeToggle`): one lock switch, icons `dashboard_2_edit` (edit), `instant_mix` (perform).

## Drive in Edit

- `Paneldriveinedit` (default on); `state` carries it as `editDrive`.
- In `edit` three hit areas drive: button LED (or printed icon), fader track, encoder arc.
- Hit area: the shape grown by `PAD` px (4), a constant of each drive component (`perform/area.ts`).
- A press there drives as in `perform` and is marked `defaultPrevented`: no selection, cell drag or rectangle.
- Wheel and double click work there too; elsewhere the cell keeps its `edit` gestures.
- Unbound cells have no hit area. Off: no hit areas; the host ignores `drive` in `edit`.
- The cursor of the gesture shows over the hit area only; TouchDesigner maps `move`, `ns-resize` to arrow cursors ([cursor](panel-host.md#cursor)).

## Gestures

- One component per control kind holds its gesture and constants: `web/src/components/perform`.
- Fader and encoder share `Gesture` (`perform/gesture.ts`); maths in `web/src/gestures.ts`.
- `web/src/state/drive.ts` only sends `drive`: moves once per frame, presses at once.
- A bound cell in `perform` takes the gesture of its kind; unbound cells do nothing.
- Fader: vertical drag from the press point, relative to the host position; a tap sends nothing.
- Encoder: vertical and horizontal drag; up or right is more.
- Travel: the fader's track height; 200 px for an encoder.
- Wheel over a fader or encoder: one step per notch (0.01; an int or menu: one value).
- Notches faster than the host answers (250 ms) count from the notch before.
- Double click (two presses within 400 ms): `act` `reset` of the control, the preset value.
- A drag that moved is no first press of a double click.
- Button: 1 on pointerdown, 0 on release, cancel or lost capture; `Session` handles toggle, menu, action.
- A release acts on the bindings of its press, also after a page turn ([layers](layers.md#held-buttons)).
- Pointer capture: moves outside the cell keep driving it; a held drag goes on outside the panel.
- Touch: `touch-action: none`; two fingers drive two cells.

## Fine adjustment

- Shift: x0.1 for a drag and a wheel step; it refines a gesture and selects no edit.
- The page gets Shift in a browser, and from the TouchDesigner panel through `keys`.
- Touch has no fine mode.

## Hover

- Two hovers, one at a time: cell hover (select or drag), value hover (drive).
- Cell hover: raised fill and rim, in `edit` only.
- Value hover: over a drive hit area (the whole bound cell in `perform`) and during a drive drag.
- Value hover: the light glows at half a flare (`--hover-glow`).
- Fader and encoder: a knob outline at the parameter position; the pickup line stays above it.
- Picked up, the knob frames the physical line; while waiting, it ends the travel outline.
- Button: an outline 3 px around the LED or printed icon.
- Fades in 120 ms; fades out 260 ms after 180 ms (`--hover-*`, `lights.css`); none with reduced motion.
- Moving on to the cell hover: the cell hover shows at once, the value hover fades out.
- Unbound cells show neither hover. A dragged fader or encoder shows no press fill; a pressed button does.
- `Area.aimed` sets `.drive.aimed`; the cell sets `--hover` with `:has()`.
- Hover tracks `pointermove` without buttons; `pointerleave` clears it.
