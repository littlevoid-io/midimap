# New device: Python driver

A `driver.py` for a device its tables cannot express. For coding agents. Tables: [formats](formats.md); start, feedback, LED levels: [device](device.md).

## When

- Table first ([driver table](formats.md#driver-table), profile `encoding`); a driver only for what it cannot hold: RGB LEDs, SysEx feedback, display text, readiness by device mode, a message on another number than its source.
- Ask the user first ([new-device.md](new-device.md#step-6-driver)); with that agreement, follow this page.

## Shape

- `devices/<id>/driver.py`: one subclass of `Driver` (`midimap.drivers.driver`); the catalog finds it.
- It runs on `devices/<id>/driver.tsv`: name, ports, `start`, `stop`, `ready`, `encoder`, `feedback` all apply.
- Imports: standard library, `midimap.core`, `midimap.drivers`; no TouchDesigner (it runs in both hosts).
- The same in a project's `Devicefolder`: the imports run under the package in use ([device folders](device.md#device-folders)).
- One instance serves every session: no state in it. A hook returns a list of messages (tuples of ints).

## Class attributes

| Attribute | Default | Set it when |
|---|---|---|
| `HANDSHAKE` | `False` | `report` answers the start; the table's `ready` sets it too |
| `IDENTIFY` | `False` | The device answers `F0 7E 7F 06 01 F7` (probed); the host then sees another host |
| `RELATIVE` | `False` | The host can switch the encoders to ticks (`connect` gets `relative`) |
| `FLOORS` | `{}` | Kinds with an RGB LED, each with its brightness at level 0: `dict.fromkeys(["button"], 0.15)` (ruff RUF012 refuses a literal); the default of `Ledmin<kind>` while this driver is in use |

## Hooks

| Hook | Called | Returns |
|---|---|---|
| `connect(controls, relative)` | At the start, after the table's `start` | Messages that set the device up |
| `disconnect()` | At the stop, before the table's `stop` | Messages that release the device |
| `report(message)` | Every message, before `input` | `Report(name, value)`, else `super().report(message)` |
| `ready(report)` | Each report but identity | Whether the device is ready; default: value not 0 |
| `input(sources, message)` | Messages no report took | `Input`, else `super().input(sources, message)` |
| `light(control, index, color)` | The LED of a kind in `FLOORS` changed | Messages; `color`: 7-bit RGB, black when off or unbound |
| `label(control, index, text)` | The label of a control changed | Messages |
| `value(control, index, text)` | The value text of a control changed | Messages |
| `position(control, value)` | The host sets an absolute encoder, 0..1 | Messages |
| `title(preset, page, note)` | The resting display text changed | Messages |

- `index`: the profile `index`; a control without one gets no `light`, `label`, `value`.
- The base diffs the states sent against the new ones: a hook runs only for a changed field.
- Order per control: table value echo, `light`, `label`, `value`; then positions, then `title`.
- `color` is at its brightness already: `Ledmin<kind>` at level 0, full at 1 ([LED levels](device.md#led-levels)).
- `sources`: profile controls by source name (`ch1ctrl86`); `Input(control, value)`: 0..1, or ticks with `relative=True`.
- Report names are the driver's own; the host reads only `ready(report)` and `identity`.

## Helpers

- `midimap.drivers.midi`: `Message`, `Color` (7-bit RGB), `Report`, `FULL` (127).
- `sysex(header, *data)`: `header` from `F0`, closed by `F7`; raises on a byte above 7F.
- `printable(text)`: display bytes, ASCII 20-7E, others `?`. `ticks(value, encoding)`: `offset`, `twos`, `signed`.
- Display text: the core cuts nothing; `title`, `label`, `value` cut each line to what the source sends.

## Template

An invented device; every byte comes from its `notes.md`. Its host mode answer is the table's `ready`.

```python
"""Acme Pads driver: pad LEDs and a two-line display in host mode. Protocol and marks: `notes.md`."""
from midimap.core.profile import Control
from midimap.drivers.driver import Driver
from midimap.drivers.midi import Color, Message, printable, sysex

HEADER = (0xF0, 0x00, 0x11, 0x22, 0x01)
HOST_ON, HOST_OFF = (0x10, 0x01), (0x10, 0x00)
# Pad LED `... 20 <led> <R> <G> <B> F7`: pad 1 is note 36 and LED 0.
LED, FIRST_PAD, DISPLAY = 0x20, 36, 0x30


class AcmePads(Driver):
    FLOORS = dict.fromkeys(["button"], 0.1)

    def connect(self, controls: list[Control], relative: bool) -> list[Message]:
        return [sysex(HEADER, *HOST_ON)]

    def disconnect(self) -> list[Message]:
        return [sysex(HEADER, *HOST_OFF)]

    def light(self, control: Control, index: int, color: Color) -> list[Message]:
        return [sysex(HEADER, LED, index - FIRST_PAD, *color)]

    def title(self, preset: str, page: str, note: str) -> list[Message]:
        return [sysex(HEADER, DISPLAY, *printable(preset), 0x00, *printable(page))]
```

## Check on the device

- Hardware path only: the probe COMP and safety rules of [new-device.md](new-device.md#hardware-only-safety-rules-binding).
- Append to the existing probe log `tests/probes/<id>.tsv` with new labels (`d01`); at most 3 requests.
- Send by hand in the host's order: start, identity request; wait for the `ready` answer; then feedback.
- Feedback sent before the answer may be lost: the MiniLab display showed text only after it.
- End with the stop; the device as the [limits](#limits) define it.

## Tests

- Every device folder runs `tests/test_conformance.py`: load, start and stop, decode of each source, feedback.
- A probe log `tests/probes/<id>.tsv` runs `tests/test_probes.py`: logged sources decode, the handshake answer is there.
- Device test `tests/test_<id>.py` as `tests/test_minilab3.py`: `MemoryDevice(DEVICES["<id>"], choice=("", ""))`, `Rig`, `host.receive`, `device.sent`.
- A device with a test already: extend that file. Other tests the driver breaks: [step 8](new-device.md#step-8-checks-and-done).
- Assert whole messages copied from `notes.md`, not ones built with the driver's helpers.
- Checks: the Python checks of the [README](../README.md#key-commands); `npm run test:python` (the suite in Pyodide).

## Limits

- Send only messages the vendor documents or the probe confirmed; never a memory or firmware write.
- Pair every `connect` with a `disconnect` that returns the device to where it was found:
  - its program and mode; its own lights and screen may come back only at the first control use
  - a restore message no source documents for this device is not sent; it goes to "Not tested"
- Cannot express: a second port pair, delays between messages, a bank that changes what a source means, values read back.
