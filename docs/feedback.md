# Device feedback

What the device shows: display text, LED levels and pulse lights. Start and ports: [device.md](device.md). Driver hooks: [new-device-driver.md](new-device-driver.md).

## Display text

- Resting text: the stationary display, three lines (`core/display.py`, `titleLines`).
- Line 1: the current preset; `Live` without one. Line 2: `Page <page> / <pages>`, a draft page counted.
- Line 3: `Layer <n>` above layer 1, then the page note: `Draft`, `Empty` or nothing.
- `Flush` composes it; `Feedback.show` sends it when a line changed, after states and positions.
- Sent again after start, readiness change, reconnect and `Relight` (`forget`).
- Temporary text: name and value of an encoder or fader, on touch or change; the device times it out.
- Characters outside ASCII 20-7E hex become `?`. The core cuts nothing; a driver cuts to what its source sends.
- MiniLab 3: two lines of at most 31 characters ([driver.py](../src/midimap/devices/minilab3/driver.py)).
- XL3: a long preset name is cropped.

## LED levels

- An LED shows a level 0..1 (`core/lights.py`, `level`), by the light of the first binding:
  - toggle, momentary, pulse: 0 or 1 by the value (`Light.index`), not by the control's position
  - int, menu: `index / (steps - 1)`; float: the control's position; action: full
- Brightness: from `Ledmin<kind>` at level 0 to full at 1 (`drivers/driver.py`, `shade`), for the kinds in `FLOORS`.
- Default of `Ledmin<kind>`: the driver's own floor (`FLOORS`), in every host; a value set on the par wins.
- A kind without a par (only a project driver lights it): the driver's floor.
- XL3: LEDs on encoders and buttons; faders have none (`LIT`). Low button levels look dimmer.
- MiniLab 3: the RGB LEDs of pads 1-8.
- Midi Fighter Twister: the RGB segment of each encoder, as hue and brightness (not probed).
- The table driver sends positions (`feedback` `value`), not levels.

## Pulse lights

- A pulse keeps no value: TouchDesigner's `pulse()` restores the par after one cook; the browser stores none.
- A control bound to a pulse or an action is lit (`core/flashes.py`, `Flashes`; an encoder too):
  - while its button is held on the device (`Session.down`), or its pulse reads on
  - for at least `FLASH` (0.2 s) from a press, a host write (`Host.apply`) or an action run
- A `Device.later` flush turns the flash off; one ending within `EARLY` (0.05 s) counts as over.
- An encoder on a pulse is off at rest; crossing the middle fires and flashes it.
- The panel light follows the same state on both hosts.
