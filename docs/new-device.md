# New device

Method to add a MIDI controller: find every input and output, then write its profile, notes and driver setup. Agent brief: [new-device-brief.md](new-device-brief.md).

| Topic | File |
|---|---|
| Probing in TouchDesigner: rules, probe COMP, reading, sending | [new-device-probe.md](new-device-probe.md) |
| Questions to the human, output and mode tests | [new-device-dialogue.md](new-device-dialogue.md) |
| Profile and driver decisions | [new-device-profile.md](new-device-profile.md) |
| Notes template, report format | [new-device-notes.md](new-device-notes.md) |
| Table formats | [formats.md](formats.md) |

## Locations

The only place these docs name file locations; update it when files move.

| What | Path |
|---|---|
| Device folder | `src/midimap/devices/<id>/`: found by its profile, no registration |
| Profile | `src/midimap/devices/<id>/profile.tsv` |
| Notes | `src/midimap/devices/<id>/notes.md` |
| Driver table (name, ports; generic settings) | `src/midimap/devices/<id>/driver.tsv` |
| Python driver (draft) | `src/midimap/devices/<id>/driver.py`, tests `tests/test_<id>.py` |
| Driver menu | `src/midimap/devices/catalog.py`: one item per device folder |
| Probe log | `tests/probes/<id>.tsv` |
| Panel icons | `web/src/icons.ts` |
| Reference device | `lcxl3`: `devices/lcxl3/` (profile, notes, driver table, `driver.py`), `tests/test_drivers.py` |

- `<id>`: lowercase letters and digits, the model's short name (`lcxl3`).
- The check of every profile, with its driver table: `tests/test_devicetools.py`.

## Phases

```mermaid
flowchart TD
  docs[Vendor documents] --> ports[Ports]
  ports --> identity[Identity]
  identity --> inputs[Inputs]
  inputs --> outputs[Outputs]
  outputs --> modes[Modes]
  modes --> files[Files and checks]
```

| Phase | Find out | Result |
|---|---|---|
| 1 Vendor documents | Controls, messages, modes, feedback, as documented | Source list, draft control table marked `doc` |
| 2 Ports | Names per OS; which port carries controls, which takes feedback | Ports table |
| 3 Identity | Answer to `F0 7E 7F 06 01 F7`: port, delay, bytes | Identity section |
| 4 Inputs | Per control: type, channel, number, range, encoding, release | Controls table, probe log |
| 5 Outputs | LEDs, colours, rings, displays, positions; one message type at a time | Feedback table |
| 6 Modes | Device modes, banks, Shift; host mode entry, echo, exit; stop message | Modes section, `start`, `stop` |
| 7 Files | Profile, driver table or driver, notes; checks | Files, check output |
| 8 Marks | Each fact `probed`, `doc`, `community` or `assumed` | Marks in notes and report |

- Without hardware: phases 1, 7, 8; facts of phases 2-6 marked `doc`; notes list what to probe.
- Phases 2-6 run in TouchDesigner: [probe](new-device-probe.md), [dialogue](new-device-dialogue.md).

## Vendor documents

Read in this order; record title, version, date read and URL in the notes.

| Source | Gives |
|---|---|
| Programmer's reference, MIDI implementation chart | Messages in and out, SysEx header, host mode, LED and display messages |
| User manual | Controls, factory template, modes, Shift functions, port names |
| Editor or configurator manual | What the user can change: channels, numbers, encoder modes |
| DAW scripts the vendor ships (Ableton, Bitwig, Logic) | Host mode, colours, port roles as used in practice |
| Community scripts, forums, GitHub (`<device> sysex`) | Undocumented messages; mark `community` |
| Product photo | Layout, printed legends and icons |

- Record facts, not text; copy no code from scripts.
- A device with editable templates: profile the factory template, or the host mode where it exists.
- Search queries name the device only.

## Marks

| Mark | Meaning |
|---|---|
| `probed` | Seen on the device in this probe; date and firmware in the notes |
| `doc` | Vendor document only |
| `community` | Third-party source only; link in the notes |
| `assumed` | Inferred: a pattern continued, a position from a photo |

- A probe that contradicts a document: `probed`, and a line under "Vendor document differs".
- A fact probed on part of a group: the rest stays `doc`.

## Lessons from the reference device

- Controls of one device used several channels: never assume one channel.
- The host mode lived on the second USB port: Windows `MIDIIN2 (<name>)`, `MIDIOUT2 (<name>)`.
- A number after a Windows port name is a list position; it changes.
- The host mode answered its enable message only on a change: send off, then on.
- That echo was the handshake; the driver waits for it before input counts.
- A new MIDI In DAT replayed buffered messages: input before the start is a leftover.
- Shift and Mode buttons owned their LEDs; Mode sent a mode report, no control message.
- One button had no LED among lit neighbours: test every LED.
- The position of one button was assumed from a photo for long: ask the human.
- A documented "touch" event was motion-based: measure what a document claims.
- A documented feature (fader pickup) had no explanation: leave it marked untested.
- No message asked fader positions: a fader is known from its first move.
- Display text was ASCII; long text was cropped by the device.
- The DIN outputs were MIDI ports too: never send to them.

## Done

- `uv run python -m tools.profilecheck <profile> --driver <driver table> --log <probe log>`: 0 errors.
- Every warning of that check is explained in the notes or the report.
- `uv run pytest` passes; with Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- Notes follow the [template](new-device-notes.md); every fact has a mark.
- Probe COMP destroyed, device back in the mode it was found in.
- Report in the [format](new-device-notes.md#report).
