# Device

Value math, device start and drivers. Driver table: [formats.md](formats.md#driver-table).

## Values

- The parameter owns the value; `Session` reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`.
- After an edit elsewhere or a page change, `syncs` returns positions to send.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Fader: ignored until within 0.03 of the parameter's position, or crossing it.
- `physical`: where each control is at the device; unknown until it sent a position.
- `pickup`: a fader waits for soft takeover.
- Int, menu, toggle, pulse take whole values, rounded half up.
- The position inside a step is kept.
- Button on a menu or int (`range`): each press steps on, wrapping; release does nothing.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- Button LEDs dim to `Ledminbutton` while their value is at `min`.
- An absolute encoder without position feedback has no soft takeover: it jumps.

## Auto-map layout

- Switches go on buttons; everything else on encoders, then faders.
- Starts at the start control; only controls with feedback, in profile order.
- Overflow goes to the next page.

## Start and ready

- Input counts once the device answered the start message (`Status` `ready`).
- A driver without a handshake (generic without `ready`) is ready at once.
- A new MIDI In DAT replays messages TouchDesigner buffered; they are ignored.
- The device start runs one frame after `Load`: ports follow `table_device` when they cook.
- A port the MIDI operators cannot open: `Status` `device not connected`.
- Nothing is sent while `midiout` has no open port.

## Reconnect

- A device connected or disconnected (`execute_devices`, any device) empties the ports.
- `Status` is `reconnecting`; `Load` restarts the device 30 frames after the last change.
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
- Members: `NAME`, `HANDSHAKE`, `start`, `stop`, `decode`, `feedback`, `position`, `title`.
- Messages are tuples of bytes.
- `Generic` without a driver table: no start, absolute encoders, no feedback.
- `lcxl3`: Launch Control XL 3 in DAW mode; notes: [profiles/lcxl3.md](../profiles/lcxl3.md).
