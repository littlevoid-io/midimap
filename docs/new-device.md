# New device

Method to add a MIDI controller: find every input and output, then write its profile, notes and driver setup. Agent brief: [new-device-brief.md](new-device-brief.md).

| Topic | File |
|---|---|
| Probing in TouchDesigner: rules, probe COMP, log, sending | [new-device-probe.md](new-device-probe.md) |
| Requests to the human, output and mode tests | [new-device-dialogue.md](new-device-dialogue.md) |
| Profile and driver decisions, device patterns | [new-device-profile.md](new-device-profile.md) |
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
| Reference devices | `devices/lcxl3/` (with `driver.py`), `devices/minilab3/` (driver table only) |

- `<id>`: lowercase letters and digits, the model's short name (`lcxl3`).
- The check of every device, with its driver table and probe log: `tests/test_devicetools.py`.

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
| 1 Vendor documents | Controls, layout, physical properties, messages, modes, feedback | Sources, draft control table marked `doc` |
| 2 Ports | Exact names per OS; which port carries controls, which takes feedback | Ports table |
| 3 Identity | Answer to `F0 7E 7F 06 01 F7`: port, delay, bytes | Identity section |
| 4 Inputs | Per control: type, channel, number, range, encoding, release | Controls table, probe log |
| 5 Outputs | LEDs, colours, rings, displays, positions | Feedback table |
| 6 Modes | Device modes, banks, Shift; host mode connect, answer, disconnect | Modes section, `start`, `stop` |
| 7 Files | Profile, driver table or driver, notes; checks | Files, check output |
| 8 Marks | A mark on each fact | Marks in notes and report |

- Without hardware: phases 1, 7, 8; facts of phases 2-6 marked `doc` or `script`; notes list what to probe.
- Phases 2-6 run in TouchDesigner: [probe](new-device-probe.md), [dialogue](new-device-dialogue.md).

## Vendor documents

Read in this order; record title, version, date read and URL in the notes.

| Source | Gives |
|---|---|
| Programmer's reference, MIDI implementation chart | Messages in and out, SysEx header, host mode, LED and display messages |
| User manual | Panel figure, controls, factory program, modes, Shift functions, port names |
| Editor or configurator manual | What the user can change: channels, numbers, encoder modes, acceleration |
| DAW scripts the vendor ships (Ableton, Bitwig, FL Studio, Logic) | Host mode, colours, display, port roles as used in practice |
| Community scripts, forums, GitHub (`<device> sysex`) | Undocumented messages |
| Product page images | Layout, printed legends and icons |

- Without a programmer's reference, a vendor-shipped script counts as the document for sending: mark `script`.
- Record facts, not text; copy no code from scripts.
- A device with editable programs: profile the factory program, or the host program where it exists.
- Search queries name the device only.

## Layout and physical properties

Taken from documents before the first request to the human; never asked for what a figure shows.

- Per control: position, kind, endless or end stops, detents, push click, pressure, printed legend.
- PDF: download it (`curl -L -o <scratch>/<folder>/<name>.pdf <url>`, a new empty folder per download).
- Find the panel figure in the contents ("Overview", "Front panel"); open those pages with the file-read tool.
- The file-read tool renders PDF pages (`pages: "12-13"`) and images; download product images the same way.
- A property no document shows: ask one yes/no question for it ([dialogue](new-device-dialogue.md#questions)).

## Marks

| Mark | Meaning |
|---|---|
| `probed` | Seen on the device in this probe; date and firmware in the notes |
| `doc` | Vendor document only |
| `script` | A vendor-shipped DAW script only; the notes name the script and version |
| `community` | Third-party source only; link in the notes |
| `assumed` | Inferred: a pattern continued, a grid cell chosen |

- A probe that contradicts a document: `probed`, and a line under "Vendor document differs".
- A fact probed on part of a group: the rest stays `doc`.

## Done

- `uv run python -m tools.profilecheck <profile> --driver <driver table> --log <probe log>`: 0 errors.
- Every warning of that check is explained in the notes or the report.
- `uv run pytest` passes; with Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- The new folder joins the `Driver` menu by itself; a test that fails only on the menu is reported, not edited.
- Notes follow the [template](new-device-notes.md); every fact has a mark.
- Probe COMP destroyed, device back in the program it was found in.
- Report in the [format](new-device-notes.md#report).
