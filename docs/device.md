# Device

Device start, port detection, the automatic driver, another host, reconnect, retry, drivers and device folders. Feedback: [feedback.md](feedback.md). Value math: [values.md](values.md). Driver table: [formats.md](formats.md#driver-table).

## Start and ready

- Input counts once the device answered the start message (`Status` `ready`).
- A driver without a handshake (generic without `ready`) is ready at once.
- Start, readiness, reconnect: `core/connection.py` (`Connection`), on the `Device` port; status text: `core/status.py`.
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
- Detection starts again at load, `Reload`, a port par change, a reconnect and a [retry](#retry).
- `Active` off: the stop goes to the best pair; no other pair is tried.
- A driver without naming (no `port`): no automatic pick.
- Ports in use: `Inportused`, `Outportused`; browser event `ports`. Detection never writes `Inport`, `Outport`.

## Automatic driver

- `Driver` `auto` (Automatic, the default): the device is chosen by the port names present.
- Rule: the first device in menu order with a port pair by its `port`, `exclude` (`core/candidates.py`, `matching`).
- None found: `generic`, `Status` `device not connected` ([retry](#retry)).
- Several found: the first; the TouchDesigner log names the others.
- Code: `Catalog.choose` (`devices/catalog.py`), in both hosts.
- Port names: TouchDesigner reads `sysinfo.MIDIInputs`, `MIDIOutputs`; the browser host asks the page (`Device.scan`).
- Chosen again at start, `Reload`, a `Driver` change, after a reconnect settled and at a retry while none is found.
- Another device after a reconnect: its profile loads, the device restarts; the same: as [reconnect](#reconnect).
- `Driverused` (read-only): the device in use, also for an explicit `Driver`.
- `Profile`, `Ledmin<kind>` defaults and the panel's device name follow `Driverused`.
- Browser host: `createMidimap({ device })`, default `auto` ([browser](browser.md#device)).
- `generic` in TouchDesigner: the profile of `Profile` or `in_profile` ([component](component.md#pars)).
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

## Retry

- A failed start (`device not connected`, `no answer from the device`) runs again after a delay.
- Delays: `FIRST` (1 s), then twice the one before, at most `LAST` (30 s).
- Code: `core/retry.py` (`Retry`), held by `Connection`; the clock of `Device.later`.
- Runs while `Active` and `Autoreconnect` (default on) are on; browser host: flag `Autoreconnect`.
- A retry is a start on the driver in use (`Driverused`): the same messages once a pair opens.
- `Driver` `auto` without a device found: the start fails (`Device.missing`); the panel loads on `generic`.
- A retry then chooses the device again (`Device.seek`); a device found loads its profile and starts.
- Still none found: the next retry follows the doubled delay.
- Never missing: an explicit `Driver` (also `generic`), a table on `in_driver`, ports set by hand.
- The failed status stays during a retry; `ready` or the next failure replaces it.
- A device change, `Reload`, a restart and `ready` drop the pending retry; delays begin at 1 s again.
- `Autoreconnect` off drops the pending retry; on, while a start failed, the next follows after 1 s.

## Drivers

- A driver is a `Driver` (`drivers/driver.py`) on a driver table; messages are tuples of bytes (`drivers/midi.py`).
- `Driver` does what the table sets up; a device's `driver.py` holds one subclass that overrides hooks.
- Writing one: [new-device-driver.md](new-device-driver.md).
- Without a driver table: no start, absolute encoders, no feedback, no display, no SysEx.
- Each encoder decodes by its profile `encoding`, else by the table's `encoder`; a driver's `input` first.
- Readiness: a report of the driver (`report`), ready as its `ready` says; the table's `ready` gives `ready` 1.
- `lcxl3`: Launch Control XL 3 in DAW mode ([notes](../src/midimap/devices/lcxl3/notes.md)).
- `minilab3`: MiniLab 3 in its DAW program ([notes](../src/midimap/devices/minilab3/notes.md)).
- `mft`: Midi Fighter Twister, factory bank 1, not probed ([notes](../src/midimap/devices/mft/notes.md)).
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
