# Device

Device start, port detection, the automatic driver, reconnect, feedback, drivers and device folders. Value math: [values.md](values.md). Driver table: [formats.md](formats.md#driver-table).

## Start and ready

- Input counts once the device answered the start message (`Status` `ready`).
- A driver without a handshake (generic without `ready`) is ready at once.
- Start, readiness, reconnect and status text: `core/connection.py` (`Connection`), on the `Device` port.
- The start ends with an identity request ([another host](#another-host)).
- Time: the host clock in seconds (`Device.now`); delays are `Device.later` requests.
- A report carries its receive time; one received at or before the start is a leftover.
- So the messages a new MIDI In DAT replays from TouchDesigner's buffer are ignored.
- The device starts once `Device.open` reports the ports open: one frame after `Load` in TouchDesigner.
- A port the MIDI operators cannot open: `Status` `device not connected`. Nothing is sent without an open port.

## Port detection

- `Inport` and `Outport` both empty (the default): the ports are found by name.
- Either set by hand: that pair, as set, never replaced; an empty side has no port.
- Code: `core/detection.py` (`Detection`), `core/candidates.py` (`pairs`).
- The host lists the port names (`Device.scan`) and opens a pair (`Device.open`).
- Naming: `port`, `role`, `exclude` of the device's driver table ([formats](formats.md#driver-table)).
- Candidates: names with the `port` token as a whole word; other devices never open.
- A number after the token is the unit (`LCXL3 <n>`); a name without one is unit 0 (`Minilab3`).
- Order: lowest unit first; per unit the driver's roles first, equal roles first.
- XL3 roles: `MIDIIN2`/`MIDIOUT2`, then `DAW`, then the plain port; `MIDIOUT3`, `MIDIOUT4` excluded (`driver.tsv`).
- MiniLab 3: `MIDIIN`, `MIDIOUT` excluded; only the plain pair `Minilab3` is tried.
- Each pair gets the start; an answer within `TRY` (1 s) keeps it; else the next pair opens.
- A driver without a handshake (generic without `ready`): the best pair opens and stays.
- After the last pair: ports closed, `Status` `no answer from the device`. No candidate: `device not connected`.
- Detection starts again at load, `Reload`, a port par change and a reconnect.
- `Active` off: the stop goes to the best pair; no other pair is tried.
- A driver without naming (no `port`): no automatic pick.
- Ports in use: `Inportused`, `Outportused`; browser event `ports`. Detection never writes `Inport`, `Outport`.

## Automatic driver

- `Driver` `auto` (Automatic, the default): the device is chosen by the port names present.
- Rule: the first device in menu order with a port pair by its `port`, `exclude` (`core/candidates.py`, `matching`).
- None found: `generic`. Several: the first; the TouchDesigner log names the others.
- Code: `Catalog.choose` (`devices/catalog.py`), in both hosts.
- Port names: TouchDesigner reads `sysinfo.MIDIInputs`, `MIDIOutputs`; the browser host asks the page (`Device.scan`).
- Chosen again at start, `Reload`, a `Driver` change and after a reconnect settled.
- Another device after a reconnect: its profile loads, the device restarts; the same: as [reconnect](#reconnect).
- `Driverused` (read-only): the device in use, also for an explicit `Driver`.
- `Profile`, `Ledmin<kind>` defaults and the panel's device name follow `Driverused`.
- Browser host: `createMidimap({ device })`, default `auto` ([browser](browser.md#device)).
- `generic` in the browser host: no profile, an empty panel; no `in_profile` there.

## Another host

- Another host on the device (a browser beside TouchDesigner, two tabs): the status gets a note.
- Status: `<device status>, another host uses the device`; in `Status` and the panel header (grey dot).
- Code: `core/sharing.py` (`Sharing`), held by `Connection`; bytes: `drivers/identity.py`.
- Signal: the MIDI identity request `F0 7E 7F 06 01 F7`; the device answers every host on its port.
- A host asks at the start and every `PERIOD` (2 s) while it uses the device.
- An answer within `ANSWER` (1 s) of an own unanswered request is its own; any other sign: another host.
- The note goes at the first request `GONE` (5 s) after the last sign.
- `Active` off, a reconnect: no requests, no note. Drivers with `IDENTIFY`: `lcxl3`, `minilab3`.
- Not seen: a host that does not ask (a DAW that only listens), or one on another port.
- A paused TouchDesigner timeline stops its requests: the other host loses the note after 5 s.

## Reconnect

- A device connected or disconnected (`execute_devices`, any device) empties the ports; `Status` `reconnecting`.
- The device starts again `SETTLE` (0.5 s) after the last change; detection from the best pair.
- The tables are not read again; map, pages, auto group, fader and button positions stay.
- `Reload` also restarts the device.

## Display text

- Resting text: the stationary display, three lines (`core/display.py`, `titleLines`).
- Line 1: the current preset; `Live` without one. Line 2: `Page <page> / <pages>`, a draft page counted.
- Line 3: `Layer <n>` above layer 1, then the page note: `Draft`, `Empty` or nothing.
- `Flush` composes it; `Feedback.show` sends it when a line changed, after states and positions.
- Sent again after start, readiness change, reconnect and `Relight` (`forget`).
- Temporary text: name and value of an encoder or fader, on touch or change; the device times it out.
- Characters outside ASCII 20-7E hex become `?`. The core cuts nothing; a driver cuts to what its source sends.
- MiniLab 3: two lines of at most 31 characters ([driver.py](../src/midimap/devices/minilab3/driver.py)).

## LED levels

- An LED shows a level 0..1 (`core/lights.py`, `level`), by the light of the first binding:
  - toggle, momentary, pulse: 0 or 1 by the value (`Light.index`), not by the control's position
  - int, menu: `index / (steps - 1)`; float: the control's position; action: full
- Brightness: from `Ledmin<kind>` at level 0 to full at 1 (`drivers/driver.py`, `shade`), for the kinds in `FLOORS`.
- Default of `Ledmin<kind>`: the driver's own floor (`FLOORS`), in every host; a value set on the par wins.
- A kind without a par (only a project driver lights it): the driver's floor.
- XL3: LEDs on encoders and buttons; faders have none (`LIT`). Low button levels look dimmer.
- MiniLab 3: the RGB LEDs of pads 1-8.
- The generic driver sends positions, not levels.

## Pulse lights

- A pulse keeps no value: TouchDesigner's `pulse()` restores the par after one cook; the browser stores none.
- A control bound to a pulse or an action is lit (`core/flashes.py`, `Flashes`; an encoder too):
  - while its button is held on the device (`Session.down`), or its pulse reads on
  - for at least `FLASH` (0.2 s) from a press, a host write (`Host.apply`) or an action run
- A `Device.later` flush turns the flash off; one ending within `EARLY` (0.05 s) counts as over.
- An encoder on a pulse is off at rest; crossing the middle fires and flashes it.
- The panel light follows the same state on both hosts.

## Drivers

- A driver is a `Driver` (`drivers/driver.py`) on a driver table; messages are tuples of bytes (`drivers/midi.py`).
- `Driver` does what the table sets up; a device's `driver.py` holds one subclass that overrides hooks.
- Writing one: [new-device-driver.md](new-device-driver.md).
- Without a driver table: no start, absolute encoders, no feedback, no display, no SysEx.
- Each encoder decodes by its profile `encoding`, else by the table's `encoder`; a driver's `input` first.
- Readiness: a report of the driver (`report`), ready as its `ready` says; the table's `ready` gives `ready` 1.
- `lcxl3`: Launch Control XL 3 in DAW mode ([notes](../src/midimap/devices/lcxl3/notes.md)).
- `minilab3`: MiniLab 3 in its DAW program ([notes](../src/midimap/devices/minilab3/notes.md)).
- A device is a folder `devices/<id>/`: profile, driver table, notes, an optional `driver.py`.
- Without `driver.py`, `Driver` runs on the device's table; the menu lists it by folder.
- Another controller: a device folder, or a profile on `in_profile` and a driver table on `in_driver` ([formats](formats.md)).

## Device folders

- `Devicefolder` (page `Device`, default `devices`, from the project folder): the project's devices.
- A device there: `<Devicefolder>/<id>/` with `profile.tsv` and `driver.tsv`; `driver.py` optional.
- `<id>`: lowercase letters and digits; not `auto` or `generic`.
- Menu `Driver`: `auto`, then built-in and project devices (`lcxl3` first, then sorted), then `generic`.
- Same id in both: the project folder wins; the log names it.
- Read at start, at `Reload` and when `Devicefolder` changes; never polled.
- Code: `merged` (`devices/catalog.py`), `load` (`devices/loader.py`); host-neutral.
- A folder that fails (parse error, not one `Driver` subclass, import error) is left out.
- Its error follows `Status`: `<status>, devices/<id>: <error>`; also in the log. The other devices stay.
- `driver.py` runs from its file, a new module each read (`<package>.devices.loaded.<id>`).
- Its `midimap` imports run under the package in use: `_midimap` in the exported tox ([export](export.md)).
- Security: a `driver.py` is code of the project folder. It loads only from `Devicefolder`, never from a table, message or the network.
- An explicit `Driver` whose folder is gone: TouchDesigner sets the menu to `auto` at the next `Reload`.
- Browser host: `midimap({ deviceFolder })` packs the app's folders; same rules, read when the worker starts ([browser](browser.md#device)).
