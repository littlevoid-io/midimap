# Device

Value math, device start and drivers. Driver table: [formats.md](formats.md#driver-table).

## Values

- The parameter owns the value; `Session` reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`.
- After an edit elsewhere or a page change, `syncs` returns positions to send.
- `syncs` runs only while the device is ready: what it returns counts as sent.
- Each rebind (start, answer, reconnect) and `relight` sends every encoder position again (`Session.forget`).
- `physical` of an encoder is empty from a rebind until the device is ready.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Fader: ignored until within 0.03 of the parameter's position, or crossing it.
- `physical`: where each control is at the device; unknown until it sent a position.
- `pickup`: a fader waits for soft takeover.
- Int, menu, toggle, pulse take whole values, rounded half up.
- The position inside a step is kept.
- Button on a menu or int (`range`): each press steps on, wrapping; release does nothing.
- Switch (toggle, pulse, momentary) on an encoder or fader: on from the middle (0.5) up.
- It writes only when the control crosses the middle: `high` on the way up, `low` on the way down.
- So a pulse fires once per rise; a toggle follows the side of the middle; no soft takeover.
- A pulse or momentary keeps its control's position; a toggle set elsewhere moves its encoder to 0 or 1.
- Before 2026-11-26 a pulse fired on every move above the middle, and the encoder snapped back to 0.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- LEDs: [LED levels](#led-levels); pulses: [Pulse lights](#pulse-lights).
- An absolute encoder without position feedback has no soft takeover: it jumps.

## LED levels

- An LED shows a level 0..1 (`core/lights.py`, `level`), by the light of the first binding, on every kind:
  - toggle, momentary, pulse: 0 or 1 by the value (`Light.index`), not by the control's position
  - int, menu: `index / (steps - 1)`, the step of the value
  - float: the control's position; action: full
- Brightness: from `Ledmin<kind>` at level 0 to full at 1 (`drivers/lcxl3.py`, `brightness`).
- XL3: LEDs on encoders and buttons; faders have none (`LIT`).
- The panel draws a switch on by `index` too; an int or a menu by its segments, as before.
- Before 2026-11-26 an encoder LED showed its position: a switch or a step between its values lit in between.
- TouchDesigner and the browser share it; the generic driver still sends positions.

## Pulse lights

- A pulse keeps no value: TouchDesigner's `pulse()` restores the par after one cook; the browser stores none.
- So a light that read the pulse showed for no time: a press, a click, a write never lit the button.
- Since 2026-11-26 a control bound to a pulse is lit (`core/flashes.py`, `Flashes`; an encoder too):
  - while its button is held on the device (`Session.down`)
  - while its pulse reads on (a library row held in the page)
  - for at least `FLASH` (0.2 s) from when it came on, or from a write of the host (`Host.apply`)
- A `Device.later` flush turns the flash off; one ending within `EARLY` (0.05 s) counts as over.
- The panel light follows the same state; TouchDesigner and the browser share it.
- An encoder on a pulse is off at rest, also above its middle; crossing the middle fires and flashes it.

## Auto-map layout

- Switches go on buttons; everything else on encoders, then faders.
- Starts at the start control; only controls with feedback, in profile order.
- Overflow goes to the next page.

## Start and ready

- Input counts once the device answered the start message (`Status` `ready`).
- A driver without a handshake (generic without `ready`) is ready at once.
- Start, readiness, reconnect and status text: `core/connection.py` (`Connection`), on the `Device` port.
- The start ends with an identity request ([another host](#another-host)).
- Time: the host clock in seconds (`Device.now`); delays are `Device.later` requests.
- A report carries its receive time; one received at or before the start is a leftover.
- So the messages a new MIDI In DAT replays from TouchDesigner's buffer are ignored.
- The device starts once `Device.open` reports the ports open: one frame after `Load` in TouchDesigner.
- A port the MIDI operators cannot open: `Status` `device not connected`.
- Nothing is sent while `midiout` has no open port.

## Port detection

- `Inport` and `Outport` both empty (the default): the ports are found by name.
- Either set by hand: that pair, as set, never replaced; an empty side has no port.
- Code: `core/detection.py` (`Detection`, held by `Connection`), `core/candidates.py` (`pairs`).
- The host lists the port names (`Device.scan`) and opens a pair (`Device.open`).
- Candidates: names with the driver token and a unit number (`LCXL3 <n>`); other devices never open.
- Order: lowest unit first; per unit the driver's roles first, equal roles first.
- XL3 roles: `MIDIIN2`/`MIDIOUT2`, then `DAW`, then the plain port; `MIDIOUT3`, `MIDIOUT4` excluded.
- Each pair gets the start; an answer within `TRY` (1 s) keeps it.
- No answer: the ports close and the next pair opens.
- After the last pair: ports closed, `Status` `no answer from the device`.
- No candidate: `Status` `device not connected`.
- Detection starts again at load, `Reload`, a port par change and a reconnect.
- `Active` off: the stop goes to the best pair; no other pair is tried.
- A driver without a handshake or without naming (`Generic`): no automatic pick.
- Ports in use: `Inportused`, `Outportused` (read-only); browser event `ports`. Detection never writes `Inport`, `Outport`.

## Another host

- Another host on the device (a browser beside TouchDesigner, two tabs): the status gets a note.
- Status: `<device status>, another host uses the device`; TouchDesigner `Status`, the panel header.
- The panel header shows it, with a grey dot: the status is not `ready`.
- Code: `core/sharing.py` (`Sharing`), held by `Connection`; bytes: `drivers/identity.py`.
- Signal: the MIDI identity request `F0 7E 7F 06 01 F7`; the device answers every host on its port.
- A host asks at the start and every `PERIOD` (2 s) while it uses the device.
- An answer within `ANSWER` (1 s) of an own unanswered request is its own.
- Any other answer, or any request received: another host.
- The note goes at the first request `GONE` (5 s) after the last sign.
- `Active` off, a reconnect: no requests, no note. Signs at or before the start are leftovers.
- Drivers with `IDENTIFY`: `lcxl3` only. `Generic` sends no SysEx it was not given.
- Not seen: a host that does not ask (a DAW that only listens), or one on another port.
- A paused TouchDesigner timeline stops its requests: the other host loses the note after 5 s.

## Reconnect

- A device connected or disconnected (`execute_devices`, any device) empties the ports.
- `Status` is `reconnecting`; the device starts again `SETTLE` (0.5 s) after the last change, detection from the best pair.
- The tables are not read again.
- Map, pages, auto group and fader and button positions stay.
- `Reload` also restarts the device.

## Display text

- Resting text: the stationary display, three lines (`core/display.py`, `titleLines`).
- Line 1: the current preset; `Live` without one (`LIVE`).
- Line 2: `Page <page> / <pages>`; the count includes a draft page shown.
- Line 3: the page note: `Draft`, `Empty` or nothing.
- `Flush` composes it; `Feedback.show` sends it when a line changed, after states and positions.
- Updates: page or page count change, preset recall, new, rename, delete, undo.
- Sent again after start, readiness change, reconnect and `Relight` (`forget`).
- Temporary text: name and value of an encoder or fader, on touch or change.
- The device shows and times out the temporary text (feature control 113); the host sends no timer.
- No truncation: characters outside ASCII 20-7E hex become `?`.
- A driver without a display (`Generic`) returns no `title` messages.

## Drivers

- A driver is a module (`lcxl3`) or an object (`Generic`).
- Members: `NAME`, `HANDSHAKE`, `IDENTIFY`, `start`, `stop`, `decode`, `feedback`, `position`, `title`.
- Messages are tuples of bytes.
- `Generic` without a driver table: no start, absolute encoders, no feedback.
- `lcxl3`: Launch Control XL 3 in DAW mode; notes: [profiles/lcxl3.md](../src/midimap/profiles/lcxl3.md).
