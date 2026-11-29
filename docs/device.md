# Device

Plug a controller in and Midimap finds it: it looks for known port names, sends the device its start message and keeps the pair that answers. From then on it mirrors your map back to the hardware, on LEDs and on the display. A controller Midimap does not know needs a device folder: two small tables, and Python only for what the tables cannot say.

See also: [formats](formats.md) for the tables, [troubleshooting](troubleshooting.md#device), [adding a device with an agent](agents/new-device.md).

## What you can do

- Use a supported controller without setup: leave `Driver` on `auto` and the ports empty.
- Force a port pair: set `Inport` and `Outport` by hand; Midimap then never replaces them.
- Add your own controller in a device folder inside the project.

## Port detection

1. Each known device names a text its ports carry (`port` in its [driver table](formats.md#driver-table)).
2. Ports with that text as a whole word are candidates; ports of other devices are never opened.
3. Midimap opens the best pair and sends the start; an answer within 1 s keeps it, else the next pair is tried.

- Two units of one model: the lowest number in the port name wins (`LCXL3 1` before `LCXL3 2`).
- `role` and `exclude` steer which of a device's several ports are tried, and which never get the start.
- A device without a handshake keeps the best pair unchecked; one without `port` needs ports set by hand.
- Detection never writes `Inport` or `Outport`; `Inportused`, `Outportused` and `Driverused` show what is in use.

## Automatic driver

- `auto` takes the first device in menu order whose ports are present; the log names the others.
- Nothing found: `generic` with an empty panel, and the search runs again at each retry.

## Reconnect and retry

- Unplugging and plugging back loses nothing: map, pages and control positions stay.
- A failed start is retried after 1 s, then with doubling delays up to 30 s, while `Autoreconnect` is on.
- Only `auto` chooses again; a `Driver`, a driver table or ports you set are retried as set.

## Another host

- A browser tab or a second TouchDesigner on the same device shows as a note in the status and a grey dot in the panel.
- Midimap notices through MIDI identity requests it did not send; the note clears 5 s after the last one.
- Seen only on `lcxl3` and `minilab3`, and only for hosts that ask: a DAW that just listens stays invisible.

## Feedback

- An LED shows the first binding of its control: on or off for switches, the position for floats, the index for menus.
- `Ledmin<kind>` sets how bright "off" is, so bound controls stay visible in the dark.
- Pulses and actions keep no value: their light is on while held and at least 0.2 s after a run.
- The display rests on preset, page and layer; touching a control shows its name and value.
- A device set up by tables alone gets positions back (`feedback` `value`), no brightness levels.

## Device folders

A device folder teaches Midimap a controller: `<id>/profile.tsv` (the controls and their panel layout), `<id>/driver.tsv` (name, ports, start messages) and an optional `driver.py` for custom messages, LEDs or a display.

- They live in `Devicefolder` (default `devices` in the project folder); shipped examples: [src/midimap/devices](../src/midimap/devices).
- `<id>` is lowercase letters and digits; the id of a shipped device replaces that device.
- Folders are read at start, on `Reload` and when `Devicefolder` changes, not while you edit them.
- A broken folder is left out and its error follows `Status`.
- `driver.py` is project code: it runs only from a folder on disk, never from a table or the network.
- Without a `driver.tsv`: no start message, absolute encoders, no feedback.
- Not supported: a second port pair, NRPN, 14-bit CC pairs, aftertouch, timed message sequences, values read back.
- Writing a `driver.py`: [agents/new-device-driver.md](agents/new-device-driver.md). In a web app: [browser](browser.md).
