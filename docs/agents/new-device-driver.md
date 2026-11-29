# New device: Python driver

A device's tables cover notes, CCs, a fixed start and LEDs that echo a value. A `driver.py` adds what they cannot say: RGB colours, SysEx feedback, display text, readiness that depends on a device answer. It is one small class whose hooks turn a change ("this pad is now red") into the MIDI messages of the device. For coding agents; the method around it is [new-device.md](new-device.md).

## When

- Tables first ([formats](../formats.md)); a driver only for what they cannot hold.
- Ask the user first ([step 6](new-device.md#step-6-driver)); follow this page only with that agreement.

## How it works

- `devices/<id>/driver.py` holds one subclass of `Driver`; the catalog finds it, also in a project's `Devicefolder` ([device folders](../device.md#device-folders)).
- It runs on top of `driver.tsv`: name, ports, `start`, `stop`, `ready`, `encoder`, `feedback` all still apply.
- The base class compares the last state sent with the new one and calls a hook only for a field that changed.
- A hook returns a list of messages (tuples of ints); the host sends them.

## Entry points

- Hooks and class attributes, each with a docstring: [drivers/driver.py](../../src/midimap/drivers/driver.py).
- Helpers (`sysex`, `printable`, `ticks`, `Color`, `Report`): [drivers/midi.py](../../src/midimap/drivers/midi.py).
- Start from a shipped driver:

| Device needs | Copy from |
|---|---|
| LED colours, encoder positions, no handshake | [mft/driver.py](../../src/midimap/devices/mft/driver.py) |
| Host mode with an answer, pad colours, display text | [minilab3/driver.py](../../src/midimap/devices/minilab3/driver.py) |
| Relative encoders switched by the host, identity | [lcxl3/driver.py](../../src/midimap/devices/lcxl3/driver.py) |

## Gotchas

- Imports: standard library, `midimap.core`, `midimap.drivers` only. No TouchDesigner: the driver also runs in the browser.
- One instance serves every session: keep no state in it.
- Every byte comes from the device's `notes.md`; name it in a constant with a comment.
- `FLOORS`: write `dict.fromkeys(["button"], 0.15)`; ruff RUF012 refuses a literal.
- A control without a profile `index` gets no `light`, `label` or `value`.
- `color` arrives at its final brightness; do not scale it again.
- Display text arrives uncut: cut each line to what the device shows.
- A device that answers its start: send lights and text only after `ready` (the MiniLab lost text sent before).
- `IDENTIFY` only where the identity answer was probed.

## Limits

- Send only messages the vendor documents or the probe confirmed; never a memory or firmware write.
- Pair every `connect` with a `disconnect` that returns the device to the program and mode it was found in.
- A restore message no source documents is not sent; it goes to "Not tested".
- A driver cannot express: a second port pair, delays between messages, a bank that changes what a source means, values read back.

## Check on the device

- Hardware path only, under the [safety rules](new-device.md#hardware-only-safety-rules-binding) and with the probe COMP of new-device.md.
- Append to the probe log `tests/probes/<id>.tsv` with new labels (`d01`); at most 3 requests.
- Send by hand in the host's order: start, identity request, wait for the `ready` answer, feedback, stop.

## Tests

- Device test `tests/test_<id>.py`, modelled on [test_minilab3.py](../../tests/test_minilab3.py); extend the file where one exists.
- Assert whole messages copied from `notes.md`, not ones built with the driver's helpers.
- `uv run pytest` also runs the conformance and probe-log tests on every device folder.
- Then the Python checks of [development](../dev/development.md) and `npm run test:python` (the suite in Pyodide).
