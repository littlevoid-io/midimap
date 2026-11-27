# New device

Method to add a MIDI controller: find every input and output, then write its profile, notes and driver setup. Agent brief: [new-device-brief.md](new-device-brief.md).

| Topic | File |
|---|---|
| Probing in TouchDesigner: rules, probe COMP, log, sending | [new-device-probe.md](new-device-probe.md) |
| Requests to the human, output and mode tests | [new-device-dialogue.md](new-device-dialogue.md) |
| Profile and driver decisions, device patterns, names | [new-device-profile.md](new-device-profile.md) |
| Marks, notes template, report format | [new-device-notes.md](new-device-notes.md) |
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
| Reference devices | `devices/lcxl3/` (driver module `driver.py`), `devices/minilab3/` (tables only, probed) |

- `<id>`: lowercase letters and digits, the model's short name (`lcxl3`).
- Other device folders may be unverified: the header of their notes says what was probed.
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
| 8 Marks | A [mark](new-device-notes.md#marks) on each fact | Marks in notes and report |

- Phases 2-6 run in TouchDesigner: [probe](new-device-probe.md), [dialogue](new-device-dialogue.md).
- Without hardware: [below](#without-hardware).

## Vendor documents

Read in this order; record title, version, date read and URL in the notes.

| Source | Gives |
|---|---|
| Programmer's reference, MIDI implementation chart | Messages in and out, SysEx header, host mode, LED and display messages |
| User manual | Panel figure, controls, factory program, modes, Shift functions, port names |
| Editor or configurator manual | What the user can change: channels, numbers, encoder modes, acceleration |
| Vendor firmware source, repo docs, factory preset files | Messages and modes as the firmware runs them; factory assignments |
| DAW scripts the vendor ships (Ableton, Bitwig, FL Studio, Logic) | Host mode, colours, display, port roles as used in practice |
| Community scripts, forums, GitHub (`<device> sysex`), file decoders | Undocumented messages, file layouts |
| Product page images | Layout, printed legends and icons |

- Without a programmer's reference, a vendor-shipped script counts as the document for sending: mark `script`.
- Record facts, not text; copy no code from scripts or firmware.
- A device with editable programs: profile the factory program, or the host program where it exists.
- Search queries name the device only.

## Layout and physical properties

Taken from documents before the first request to the human; never asked for what a figure shows.

- Per control: position, kind, endless or end stops, detents, push click, pressure, printed legend.
- PDF: download it (`curl -L -o <scratch>/<folder>/<name>.pdf <url>`, a new empty folder per download).
- Find the panel figure in the contents ("Overview", "Front panel"); open those pages with the file-read tool.
- It renders PDF pages (`pages: "12-13"`) only where `pdftoppm` is installed; images always.
- Else a scratchpad script, outside the download folder, reads it with PyMuPDF: text per page, or pages as PNG.
- Run it as `uv run --no-project --with pymupdf python -I <script> <pdf>`; open the PNGs with the file-read tool.
- Product images: download them the same way; open them with the file-read tool.
- A property no document shows: ask one yes/no question for it ([dialogue](new-device-dialogue.md#questions)).

## Without hardware

- Phases 1, 7, 8 only; no TouchDesigner, no probe or dialogue docs.
- No probe log: `profilecheck` runs without `--log`.
- Marks: `doc`, `script`, `community` or `assumed`; none `probed`.
- Notes: the template's no-hardware line; "Vendor document differs" compares the sources.
- "Not tested": every fact a probe must check, with its gesture or message.

## Done

- `uv run python -m tools.profilecheck <profile> --driver <driver table>`, with hardware `--log <probe log>`: 0 errors.
- Every warning of that check is explained in the notes or the report.
- `uv run pytest` passes; with Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- The new folder joins the `Driver` menu by itself; a test that fails only on the menu is reported, not edited.
- Notes follow the [template](new-device-notes.md#notes); every fact has a mark.
- With hardware: probe log saved; probe COMP destroyed; device back in the program it was found in.
- Report in the [format](new-device-notes.md#report).
