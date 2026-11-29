# New device

You are a coding agent asked to add a MIDI controller to Midimap. The result is one folder `devices/<id>/`: a profile (its controls), a driver table (name, ports, start), notes (its protocol), and a Python driver only where the tables fall short. You read the vendor documents, probe the device through TouchDesigner where it is attached, write the files, check them and report. Work through the steps in order.

Longer than the other docs on purpose: this file is the whole instruction.

- Read first: `AGENTS.md`, [formats](../formats.md) (profile, driver table), [device](../device.md) (start, ports, drivers).
- Then read a shipped device as the worked example ([files](#files)).

## Step 0: where to work

(a) The project has the checkout: `vendor/midimap` (a submodule) or a clone `./midimap`.

- Work in that checkout, never in a second clone; run every command from its root.
- Write only the device folder, the probe log and the device test.
- In a submodule, end the report with these two lines:
  - "The new device lives in the submodule `vendor/midimap`, not in your project's history."
  - "To contribute it: in `vendor/midimap`, branch, commit, push, open a pull request to littlevoid-io/midimap."

(b) The project uses the released `midimap.tox` (no checkout).

- Write `<project>/devices/<id>/` (the `Devicefolder` of the COMP); the probe log beside it as `probe.tsv`. No device test.
- Docs by URL: `https://github.com/littlevoid-io/midimap/tree/main/docs`.
- Tools: a temporary clone in your scratchpad (`git clone --depth 1 https://github.com/littlevoid-io/midimap`); delete it at the end.
- In TouchDesigner: pulse `Reload` on the COMP; the device joins the menu `Driver`.
- End the report with: "To contribute it: a pull request to littlevoid-io/midimap copying the folder to `src/midimap/devices/<id>/`."

Both cases:

- No git commit, stash, checkout or reset unless the user asks.
- Never change the parent project's `.venv`. The `VIRTUAL_ENV` mismatch warning of `uv run` is harmless.

## Step 1: hardware or not

Decide once, before step 2:

1. Ask the user one question: "Is the <device> plugged in and is TouchDesigner open? yes/no".
2. On yes: read `sysinfo.MIDIInputs` with `execute_code` of the TouchDesigner MCP server.
3. Hardware path: the answer is yes and the server answers for this session.
4. Every other case (no, no answer, no MCP server, an error): no-hardware path. Tell the user which path.

No-hardware path:

- No TouchDesigner call, no probe log; skip every "hardware only" section.
- Marks: `doc`, `script`, `community` or `assumed`; none `probed`. Notes header: "Not probed: no hardware."
- "Not tested" lists every fact a probe must check, with its gesture or message.

## Files

| What | Path |
|---|---|
| Device folder | `src/midimap/devices/<id>/`; case (b) `<project>/devices/<id>/`. Found by its profile; no registration |
| In it | `profile.tsv`, `driver.tsv`, `notes.md`, optional `driver.py` |
| Device test | `tests/test_<id>.py`: one file per device, with or without a driver |
| Probe log | `tests/probes/<id>.tsv`; case (b) `<project>/devices/<id>/probe.tsv` |
| Worked examples | [lcxl3](../../src/midimap/devices/lcxl3), [minilab3](../../src/midimap/devices/minilab3) (probed, Python drivers); not probed: [mft](../../src/midimap/devices/mft) (driver), [mpd218](../../src/midimap/devices/mpd218) (tables only) |

- `<id>`: lowercase letters and digits, the model's short name (`lcxl3`).
- The header of a device's notes says what was probed; do not trust the rest as verified.
- Tools: web fetch and search (queries name the device only, nothing about the user's project); your scratchpad for downloads, logs and drafts; on the hardware path `execute_code` of the TouchDesigner MCP server and nothing else of it.

## Step 2: vendor documents

Read in this order; record title, version, date read and URL in the notes.

| Source | Gives |
|---|---|
| Programmer's reference, MIDI implementation chart | Messages in and out, SysEx header, host mode, LED and display messages |
| User manual | Panel figure, controls, factory program, modes, Shift functions, port names |
| Editor or configurator manual | What the user can change: channels, numbers, encoder modes, acceleration |
| Vendor firmware source, repo docs, factory preset files | Messages and modes as the firmware runs them |
| DAW scripts the vendor ships | Host mode, colours, display, port roles as used in practice |
| Community scripts, forums, GitHub (`<device> sysex`) | Undocumented messages, file layouts |
| Product page images | Layout, printed legends and icons |

- Without a programmer's reference, a vendor-shipped script counts as the document for sending: mark `script`.
- Record facts, not text; copy no code from scripts or firmware.
- A device with editable programs: profile the factory program, or the host program where it exists.

Layout and physical properties come from documents; never ask the user for what a figure shows.

- Start with an inventory of the panel figure: every control and printed element, one line per group, with its count.
- Per group, its feedback (none, single-colour LED, palette, RGB, ring, display) and the message that sets it.
- Every inventory line ends in the profile or in "Not in the profile" with its reason.
- Per control: position, kind, endless or end stops, detents, push click, pressure, printed legend.
- Downloads: `curl -L -o <scratch>/<folder>/<name>.pdf <url>`, a new empty folder each.
- PDF pages the file-read tool cannot render: a scratchpad script with PyMuPDF, `uv run --no-project --with pymupdf python -I <script> <pdf>`.
- A property no document shows: one yes/no [question](#requests), before a gesture needs it (hardware path).

## Hardware only: safety rules (binding)

- Never `delete_operator` (opens a dialog) or `save_project`.
- Every probe operator lives in one COMP, `/probe_midi`; destroy it with `.destroy()` at the end.
- Nothing is saved: no toe, no tox. Ask the user not to press Ctrl+S during the probe.
- No par changes or pulses on any existing operator; a midimap COMP is only read.
- No writes to `/local`, `/sys` or anything outside `/probe_midi`.
- Allowed: the identity request; LED, display, mode and feature messages of a document or vendor script.
- Allowed: notes and CCs to the numbers of the device's own controls; read-only queries a document lists.
- Send a message only in a form its source sends: same bytes, only the fields it varies changed.
- Never: firmware, bootloader, DFU, memory, preset or template writes, dumps to the device, factory reset.
- Never: SysEx no source describes; any message to a DIN output port.
- One message per send call. The first message of each type goes alone and is confirmed.
- Once confirmed: up to 3 clearly different messages of that type, one yes/no question each, one reply for all.
- Pair every host connect with its disconnect, sent before the next mode test and before cleanup.
- No Web MIDI in a browser, no synthesized keyboard or mouse input, no change to panes.
- The device ends in the program it was found in.

Unexpected device state (a blank screen, LEDs or a mode no test asked for):

1. Send nothing more.
2. Ask the user to move one control, or wait 5 s: "Is the screen back to normal? yes/no".
3. Still not: at most one documented message that undoes the last one (disconnect, exit).
4. Still not: stop and report; the user restores the device by hand.

## Step 3 (hardware only): probe

| Order | Find out | Result in the notes |
|---|---|---|
| 1 Ports | Exact names per OS; which port carries controls, which takes feedback | Ports |
| 2 Identity | Answer to `F0 7E 7F 06 01 F7` on each USB output in turn: input, delay, bytes | Identity |
| 3 Inputs | Per control: type, channel, number, range, encoding, release; about 4 [requests](#requests) | Controls, probe log |
| 4 Outputs | LEDs, colours, rings, displays, positions | Feedback |
| 5 Modes | Device modes, banks, Shift; host mode connect, answer, disconnect | Modes, `start`, `stop` |

Before the probe:

- Ask the user: DAW and vendor editor closed; which program or mode the device shows.
- List `sysinfo.MIDIInputs`, `sysinfo.MIDIOutputs`; record every name exactly, per OS; leave out DIN outputs (document, or ask).
- Names the port settings cannot match ([device](../device.md)): record them and the reason; no workaround.
- A midimap COMP with a device port in `Inportused` or `Outportused`: stop and ask.

### Probe COMP

One `execute_code` call; fill `IN` and `OUT` first. Row `n` of `table_ports` serves `midiin<n>` and `midiout<n>`.

```python
IN = ['<input port name>']    # sysinfo.MIDIInputs
OUT = ['<output port name>']  # sysinfo.MIDIOutputs, no DIN ports
HELPERS = '''def label(gesture):
    me.parent().store('gesture', gesture)

def row(port, data):
    probe = me.parent()
    probe.op('table_log').appendRow([port, probe.fetch('gesture', '', search=False), f'{absTime.seconds:.3f}', data])

def send(number, *data):
    out = me.parent().op(f'midiout{number}')
    if data[0] == 0xF0:
        out.sendExclusive(*data[1:-1])
    else:
        out.send(*data)
    row(f'out{number}', ' '.join(f'{byte:02X}' for byte in data))

def answer(text):
    row('human', ' '.join(text.split()))
'''
CALLBACKS = '''def onReceiveMIDI(dat, rowIndex, message, channel, index, value, input, bytes):
    dat.parent().op('probe').module.row(dat.par.id.eval(), ' '.join(f'{byte:02X}' for byte in bytes))
'''
probe = op('/').create(baseCOMP, 'probe_midi')
probe.create(textDAT, 'probe').text = HELPERS
probe.create(textDAT, 'callbacks_probe').text = CALLBACKS
ports = probe.create(tableDAT, 'table_ports')
ports.clear()
ports.appendRow(['id', 'indevice', 'outdevice', 'definition', 'channel'])
for number in range(1, max(len(IN), len(OUT)) + 1):
    ports.appendRow([number, IN[number - 1] if number <= len(IN) else '',
                     OUT[number - 1] if number <= len(OUT) else '', '', 1])
log = probe.create(tableDAT, 'table_log')
log.clear()
log.appendRow(['port', 'gesture', 'seconds', 'bytes'])
for number in range(1, len(IN) + 1):
    midiin = probe.create(midiinDAT, f'midiin{number}')
    midiin.par.device, midiin.par.id, midiin.par.callbacks = 'table_ports', number, 'callbacks_probe'
    midiin.par.bytes, midiin.par.skipsense, midiin.par.skiptiming = True, True, True
for number in range(1, len(OUT) + 1):
    midiout = probe.create(midioutCHOP, f'midiout{number}')
    midiout.par.device, midiout.par.id = 'table_ports', number
```

- Not yet run on a device: the `probe` module (`label`, `send`, `answer`) and its call from the callback. Check them on the first run.
- Next call: per operator `cook(force=True)`, then `warnings()`; empty = port open.
- Then clear the log once (`table_log.clear(keepFirstRow=True)`: buffered leftovers). After that it is append-only for the whole run.

### Log and send

- Before each request: `op('/probe_midi/probe').module.label('<label>')`, a new label each (`i01`, `o01`, `m01`).
- Send only with `module.send(<n>, 0xB0, 0x0D, 0x7F)`; SysEx with its `F0` and `F7`.
- After each reply: `module.answer('<reply as given>')`; then overwrite the scratch log file with `table_log.text`, so nothing is lost if TouchDesigner stops.
- Summarise the request: `uv run python -m tools.probelog <file> <label>`. Extra moves and overshoots do not change its guess.

## Step 4 (hardware only): dialogue

### Requests

The user answers you directly or through a lead who relays. Every request:

- is self-contained: no reference to an earlier message the user may not have seen;
- ends your turn: no waiting, no polling;
- ends with a "State" part (label, messages sent, device mode, next request) for a lead or your next turn.

```text
Request 2 of about 6: the faders and the main encoder.
1. Move fader 1 to both ends.
2. Do the same with faders 2, 3 and 4, in that order.
3. Turn the main encoder right a few clicks, then left a few clicks.
Reply "done", or the number of a step that went wrong.
Questions, one word each:
1. Did the screen show the fader's value while it moved? yes/no

State: label i02; nothing sent; device in its factory program; next: pads and strips.
```

- One request: 2 to 3 groups whose messages differ, about 6 numbered steps. About 40 controls: about 4 requests.
- Steps name controls by printed legend and position, as the manual figure shows them.
- No assumed start position, no exact count: "to both ends", "right a few clicks".
- Slow and fast turns go in different requests: each label then holds one speed.
- Extra or missing moves: read the summary first; ask again only when the profile depends on it.
- Questions: one per line, numbered, answerable with yes/no or a number from a short list.
- Never "what changed?": name the expected result and ask whether it happened ("Did pad 1 turn red? yes/no").
- Ask early what the device shows by itself (values, pad numbers, pressure): it helps the user confirm.

### Gestures

| Control as documented | Step | Shows |
|---|---|---|
| Knob, slider or fader with end stops | "Move it to both ends, slowly" | Full range |
| Endless knob or encoder | "Turn it right a few clicks (slowly, a little), then left" | Value or ticks per step, each way |
| Same, fast (next request) | "Spin it quickly right, then quickly left" | Acceleration |
| Button, push encoder | "Press and release <legend> twice" | Momentary or device toggle |
| Pad | "Tap pad 1 softly, then hard; then hold it and press harder" | Velocity, pressure |
| Strip, wheel | "Slide along the whole strip, then let go" | Range, spring back |
| Shift, Fn | "Hold Shift, move <one control of each group>, release" | What Shift changes |
| Bank, program | "Switch to bank B, tap pad 1, switch back to bank A" | Changed messages, reports |
| Documented as sending nothing (octave, hold) | "Press <legend> once" | Confirms nothing reaches the host |

### Outputs and modes

- LEDs: the first and the last of each group; the rest stay `doc` or `script`.
- Colours: off, one full colour per message (red, green, blue); a palette: a few documented entries.
- Ring or LED by value: the control's own message (type, channel, number) with 0, 64, 127.
- Encoder position: send a value, then "Turn knob 1 one step right": did its value continue from there?
- Display: the exact form of the source, ASCII, one short text; host connect first where the source does.
- Host connect: send it; log the answer; then the features that need it (display text, LEDs).
- Connect twice in a row only when the source does; else mark the second answer "Not tested".
- Device programs and banks: what the switch sends (a report, a CC); whether control messages change.

### Cleanup

1. Send the disconnect or exit of every mode entered; ask the user to restore the program it was found in.
2. Ask the user: "Is the device as you found it? yes/no".
3. `op('/probe_midi').destroy()`; check that `op('/probe_midi')` is `None`.
4. Copy the log to the probe log path ([files](#files)); drop rows that carry a serial number.

## Step 5: profile

Columns and syntax: [formats](../formats.md). The rules below are the judgment the format does not make for you.

- A source is a CC, a note or pitch bend. Not a source: aftertouch, channel pressure, program change, 14-bit CC pairs, NRPN, SysEx.
- Such controls, and the keys of a keyboard, go to "Not in the profile" in the notes.
- A physical control no source covers is a format gap: name it in the report (item 5), never drop it silently.
- One source per control: a second message of the same control (a Shift or bank variant) goes to the notes.
- A `button` reads on or off; a pad's velocity is dropped.

- Kind by what the host can do: endless (absolute or relative) is an `encoder`; end stops, sliders and strips are a `fader` (the host cannot set it, so it waits for pickup).
- Pads, footswitches and encoder pushes are a `button`; a printed control that sends nothing (octave, hold, logo) is `fixed`.

| Device pattern | Rule |
|---|---|
| Controls on several channels | Never assume one channel; record each group's channel |
| One relative encoder among absolute controls | Its own `encoding`; the driver table's `encoder` for the rest |
| Tick values unequal by direction or speed | Record slow and fast separately; acceleration may cause them |
| A device Shift that changes what a control sends | Not a Midimap Shift layer: profile the unshifted message, the shifted one to the notes, no Shift defaults there |
| Buttons that switch a device bank, sending nothing or only a report | `fixed`; profile the bank the device starts in; the report goes to the notes |
| A documented bank select that writes no memory | `start` may send it to force the profiled bank; note that the buttons still switch |
| A mirror port (Mackie Control, HUI) repeating controls | Profile the main port once; `exclude` the mirror; it goes to the notes |
| Host mode on another USB port (Windows `MIDIIN2 (<name>)`) | Use that port; record it in the Ports table |
| A host mode only in recent firmware, or one that needs a Python driver | Profile the factory program; host mode in the notes' Modes table; an open question |
| A host mode that answers its enable only on a change | `start`: disable, then enable |
| No message asks positions | A fader is known from its first move; note it |
| A documented feature without explanation | Leave it in "Not tested" |

Names and order:

- Encoders and knobs `k<n>`, faders and sliders `s<n>`, buttons `b<n>`, pads `p<n>`.
- Numbers printed on the device or in the manual name the control (`p1` is the pad numbered 1), also where they run bottom-up.
- Without printed numbers: reading order, rows top to bottom, each left to right, continuing across rows.
- A printed function: the legend, lowercase, no spaces (`pageup`, `shift`); unlabeled: the manual's name (`main`), else `<letter><n>`.
- The push of an encoder: its own `button` line, `<encoder>press`, in the cell below the encoder (else right of it), sharing a `join` named after the encoder.
- Line order is the order Follow fills controls of a kind.

Index and defaults:

- `index` is the feedback address and the Follow slot. With a driver table, feedback goes to the source's type and channel, number `index`.
- Give `index` (usually the source number) to every control Follow should fill, also without LEDs; `-` for controls kept for actions (Shift).
- `default` only for controls with a printed purpose: page arrows `page.previous`, `page.next`; Shift `layer.shift`; with Shift, `page.first`, `page.last` ([layers](../layers.md)).
- `icon`: only a name `web/src/icons.ts` defines.

Layout:

- Grid from the manual's panel figure, 1,1 at the top left; the cells are `assumed`. One column per channel strip.
- Each track takes the natural size of its controls (`web/src/tracks.ts`): the grid sets positions and order, proportions follow the figure only roughly.
- One group of equal controls: one kind, equal `width` and `height`; a row of them: one `join` run.
- Rows of one group follow each other: no empty row or column between them.
- Small controls under large ones: split the large ones over more columns (MPD218: knobs 3, buttons 2 columns).
- Name each mismatch with the figure in the notes' Layout section and in the report.

### Panel image

Required before the device is called done; needs no device and no TouchDesigner.

1. In `web/`: `npm run screenshots -- --out <scratchpad>` writes `devices/<id>.png` for every device folder.
2. A device taller than the default image: an entry in `HEIGHTS` of `web/scripts/screenshots/layouts.ts`.
3. Look at the PNG beside the vendor figure; fix the profile until positions and proportions agree.
4. Show the user both images side by side; a layout the panel cannot match goes to the report.

- Without `--out` it overwrites `docs/screenshots/devices/<id>.png`, the image of the README.
- Case (b): copy the folder into the clone's `src/midimap/devices/<id>/` for the render.

## Step 6: driver

Settings: [formats](../formats.md); port matching: [device](../device.md). Decide from the feedback inventory of step 2, before the tables.

| Device has | Setup |
|---|---|
| Notes and CCs only, no feedback | Driver table with `name` and the port settings |
| Relative encoders, one encoding for all | `encoder` |
| LEDs or rings that take a value on the control's own message | `feedback` `value` |
| A host mode entered by fixed messages | `start`, `stop`: disconnect, then connect |
| An answer or echo to the start | `ready`: its first bytes; lights and text go only after it |
| Colours, palette or hue values, brightness, display text, feedback on another channel, identity | Python driver |

- One LED per control: never `feedback value` beside a driver `light` on the same LED.
- `feedback value` sends the level 0-127: on a palette device that picks palette entries; note it.
- Ports: every name per OS of the documents; `exclude` each mirror or DIN port (`MIDIIN3`). Names no setting can match go in the notes.
- Before writing a Python driver, ask the user (or the lead). Without a yes: finish the tables and notes; report what the driver must do.
- With a yes: [new-device-driver.md](new-device-driver.md).

## Step 7: notes and marks

| Mark | Meaning |
|---|---|
| `probed` | Seen on the device in this probe; date and firmware in the notes |
| `doc` | Vendor-published only: documents, firmware source, repo docs, data files |
| `script` | A vendor-shipped DAW script only; the notes name the script and version |
| `community` | Third-party only: forum, script, decoder of a vendor file; link in the notes |
| `assumed` | Inferred: a pattern continued, a grid cell chosen |

- The table is ordered strongest first. A fact confirmed by either of two sources: the stronger mark.
- A fact that needs two sources together: the weaker mark (a vendor file read with a community decoder: `community`).
- A probe that contradicts a document: `probed`, and a line under "Vendor document differs".
- A fact probed on part of a group: the rest stays `doc`.

Notes (`notes.md`):

- Sections, their order, table columns and header lines: as [mft/notes.md](../../src/midimap/devices/mft/notes.md). Ports, Identity, Modes, Controls, Layout, Encoders, Feedback, Not in the profile, Vendor document differs, Not tested.
- A section without content stays, with "None found" or "Not probed".
- Header: sources (document, version, date read, URL; scripts with version), probe date, OS, firmware; or "Not probed: no hardware."
- Every table row has a `Mark` cell. Bytes in hex, two digits, spaced; CC and note numbers in decimal.
- About 100 lines: one row per group of controls, one per extra bank or program, each fact in one section.
- Also: the device settings the profile assumes, and how the user restores them.
- No-hardware path: "Not tested" ends with a hardware checklist, at most 8 items, most important first (ready, inputs per group, feedback, stop). Each: one action and its expected result, under a minute, doable in TouchDesigner or the browser demo.

## Step 8: checks and done

- `uv run python -m tools.profilecheck <profile> --driver <driver table>`, on the hardware path also `--log <probe log>`.
- Done: 0 errors; every warning explained in the notes or the report.
- `uv run pytest` passes; it checks every device folder, with its driver table and probe log.
- Case (b), from the clone: `uv run pytest tests/test_conformance.py --devices <project>/devices`.
- With Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- A generated trace or catalog test the new driver breaks: report it; edit it only when the user agrees.
- [Panel image](#panel-image) shown to the user beside the figure; mismatches named.
- Hardware path: [cleanup](#cleanup) done, probe log saved.

## Stop and report when

- Done ([step 8](#step-8-checks-and-done)).
- The device's ports are missing, or a midimap COMP uses them.
- TouchDesigner tools fail or answer for another session.
- The device stays in an unexpected state after the recovery steps.
- A Python driver is needed and not agreed ([step 6](#step-6-driver)).
- The user says stop, or 12 requests are used: clean up, report what is open.

## Step 9: report

Your last message to the user or the lead, in this order:

1. Files written, with paths.
2. Controls: one row per profile line, ranges kept; columns Control, Kind, Message, Index, Mark.
3. Outputs: one row per feedback message type; columns Feedback, Message, Mark.
4. Modes: start and stop messages, what the device answers.
5. Not in the profile; vendor document differs; port names, controls and layout the format cannot express; panel image paths.
6. Open questions, numbered; each answerable by the lead or one yes/no question.
7. Checks: `tools.profilecheck` errors and warnings; `pytest` summary, the tests the new driver breaks named.
8. TouchDesigner state: probe COMP destroyed, nothing saved, device program restored; or "no hardware".
9. In a submodule: the two lines of [step 0](#step-0-where-to-work).

A driver for a device already profiled: items 1, 3, 4 and 6-9; item 2 only for profile lines that changed.
