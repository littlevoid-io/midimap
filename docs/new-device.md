# New device

Exempt from the ~100-line doc limit: this one file is the whole agent instruction.

You are a coding agent asked to add a MIDI controller to Midimap. This file is your task and method.

- A device is one folder `devices/<id>/` ([where](#step-0-where-to-work)): profile (its controls), notes (its protocol), driver table.
- Find every input and output of the device, then write those files.
- Read first: `AGENTS.md`, [formats](formats.md) (profile, driver table), [device](device.md) (start, ports, drivers).
- Then the files of the reference devices ([files](#files)). Work through the steps in order.

## Step 0: where to work

Two cases; the project shows which.

(a) The project has the checkout: `vendor/midimap` (a submodule) or a clone `./midimap`.

- Work in that checkout; the device folder is `src/midimap/devices/<id>/` ([files](#files)).
- Never make a second clone. Run every command from the root of that checkout.
- Write only the device folder, the probe log and the device test; other tests: [step 8](#step-8-checks-and-done).
- In a submodule, end the report with these two lines:
  - "The new device lives in the submodule `vendor/midimap`, not in your project's history."
  - "To contribute it: in `vendor/midimap`, branch, commit, push, open a pull request to littlevoid-io/midimap."

(b) The project uses the released `midimap.tox` (no checkout).

- Write `<project>/devices/<id>/` (the `Devicefolder` of the COMP); the probe log beside it as `probe.tsv`.
- No device test. Read the docs by URL: `https://github.com/littlevoid-io/midimap/tree/main/docs`.
- Tools: a temporary clone in your scratchpad, `git clone --depth 1 https://github.com/littlevoid-io/midimap`.
- Run `tools.profilecheck` and the conformance tests from that clone on the project folder ([step 8](#step-8-checks-and-done)).
- Delete the clone at the end. In TouchDesigner: pulse `Reload` on the COMP; the device joins the menu `Driver`.
- End the report with: "To contribute it: a pull request to littlevoid-io/midimap copying the folder to `src/midimap/devices/<id>/`."

Both cases:

- No git commit, stash, checkout or reset unless the user asks.
- Never change the parent project's `.venv`.
- `uv run` warns that `VIRTUAL_ENV` does not match while the parent project's venv is active: harmless.

## Step 1: hardware or not

The prompt does not say whether the device is attached. Decide once, before step 2:

1. Ask the user one question: "Is the <device> plugged in and is TouchDesigner open? yes/no".
2. On yes: read `sysinfo.MIDIInputs` with `execute_code` of the TouchDesigner MCP server.
3. Hardware path: the answer is yes and the server answers for this session.
4. Every other case (no, no answer, no MCP server, an error): no-hardware path. Tell the user which path.

No-hardware path:

- No TouchDesigner call; skip every "hardware only" section.
- No probe log.
- Marks: `doc`, `script`, `community` or `assumed`; none `probed`.
- Notes: the no-hardware header line ([notes](#notes)); "Vendor document differs" compares the sources.
- "Not tested": every fact a probe must check, with its gesture or message.

## Files

| What | Path |
|---|---|
| Device folder | `src/midimap/devices/<id>/`, case (b) `<project>/devices/<id>/`: the catalog finds it by its profile; no registration |
| Profile | `src/midimap/devices/<id>/profile.tsv` |
| Notes | `src/midimap/devices/<id>/notes.md` |
| Driver table (name, ports; generic settings) | `src/midimap/devices/<id>/driver.tsv` |
| Python driver | `src/midimap/devices/<id>/driver.py` |
| Device test | `tests/test_<id>.py`: one file per device, with or without a driver |
| Probe log | `tests/probes/<id>.tsv`; case (b) `<project>/devices/<id>/probe.tsv` |
| Driver menu | `src/midimap/devices/catalog.py`: one item per device folder, added by itself |
| Reference devices | `devices/lcxl3/`, `devices/minilab3/` (probed, Python drivers); not probed: `devices/mft/` (driver), `devices/mpd218/` (tables only) |

- `<id>`: lowercase letters and digits, the model's short name (`lcxl3`).
- Other device folders may be unverified: the header of their notes says what was probed.

## Tools

- Vendor documents and images: web fetch, web search, downloads to your scratchpad.
- Search queries name the device only, nothing about the user's project.
- TouchDesigner (hardware path): `execute_code` of its MCP server only.
- Your scratchpad for downloads, logs and drafts.

## Step 2: vendor documents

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
- Result: sources, and a draft control table marked `doc`.

### Layout and physical properties

Take these from documents before the first request to the user; never ask for what a figure shows.

- First an inventory of the panel figure: every control and printed element, one line per group, with its count.
- Per group, its feedback: none, single-colour LED, palette, RGB, ring, display; and the message that sets it.
- Every inventory line ends in the profile or in "Not in the profile" with its reason.
- Per control: position, kind, endless or end stops, detents, push click, pressure, printed legend.
- PDF: `curl -L -o <scratch>/<folder>/<name>.pdf <url>`, a new empty folder per download.
- Find the panel figure in the contents ("Overview", "Front panel"); open those pages with the file-read tool.
- The file-read tool renders PDF pages (`pages: "12-13"`) only where `pdftoppm` is installed; images always.
- Else a scratchpad script, outside the download folder, reads the PDF with PyMuPDF: text, or pages as PNG.
- Run it as `uv run --no-project --with pymupdf python -I <script> <pdf>`.
- Product images: download them the same way. Open PNGs and images with the file-read tool.
- A property no document shows: one yes/no [question](#questions), before any gesture needs it (hardware path).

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

### Unexpected device state

A blank screen, LEDs or a mode no test asked for:

1. Send nothing more.
2. Ask the user to move one control, or wait 5 s: "Is the screen back to normal? yes/no".
3. Still not: at most one documented message that undoes the last one (disconnect, exit).
4. Still not: stop and report; the user restores the device by hand.

## Step 3 (hardware only): probe

| Order | Find out | Result |
|---|---|---|
| 1 Ports | Exact names per OS; which port carries controls, which takes feedback | Ports table |
| 2 Identity | Answer to `F0 7E 7F 06 01 F7`: port, delay, bytes | Identity section |
| 3 Inputs | Per control: type, channel, number, range, encoding, release | Controls table, probe log |
| 4 Outputs | LEDs, colours, rings, displays, positions | Feedback table |
| 5 Modes | Device modes, banks, Shift; host mode connect, answer, disconnect | Modes section, `start`, `stop` |

- Ports: [before the probe](#before-the-probe), then the [probe COMP](#probe-comp).
- Identity: the request on each USB output in turn ([send](#log-and-send)); note the input that answers and the delay.
- Inputs: about 4 [requests](#requests), each [logged](#log-and-send) and summarised.
- Outputs, then modes ([outputs](#outputs), [modes](#modes)); then [cleanup](#cleanup).

### Before the probe

- Ask the user: DAW and vendor editor closed; which program or mode the device shows.
- List the ports: `sysinfo.MIDIInputs`, `sysinfo.MIDIOutputs` (lists of names).
- Record every name exactly, per OS; leave out DIN outputs (document, or ask the user).
- Names the port settings cannot match ([rule](device.md#port-detection)): record them and the reason; no workaround.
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

- Checked on a probe run: the device table, `id` as a number, `bytes`, `skipsense`, `skiptiming`, DATs by name.
- New in this version, check on first run: the `probe` module (`label`, `send`, `answer`) and its call from the callback.
- Next call: per operator `cook(force=True)`, then `warnings()`; empty = port open.
- Then clear the log once: `op('/probe_midi/table_log').clear(keepFirstRow=True)`; those rows are buffered leftovers.

### Log and send

- Append-only for the whole run: never cleared after the start.
- Before each request: `op('/probe_midi/probe').module.label('<label>')`, a new label each (`i01`, `o01`, `m01`).
- After each reply: `module.answer('<reply as given>')`, then read `op('/probe_midi/table_log').text`.
- Overwrite the scratch log file with the whole table each time; nothing is lost if TouchDesigner stops.
- Summarise the request: `uv run python -m tools.probelog <file> <label>`.
- Rows: `<n>` received on input n, `out<n>` sent on output n, `human` an answer.
- `out<n>` and `human` rows are required: send only with `send`, record every reply with `answer`.
- The summary is order-free: extra moves, overshoots and other start positions do not change the guess.
- `op('/probe_midi/probe').module.send(<n>, 0xB0, 0x0D, 0x7F)`: sends on `midiout<n>` and logs it.
- Give SysEx with `F0` and `F7`; `send` hands the bytes between them to `sendExclusive`.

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
4. Press the main encoder once.
Reply "done", or the number of a step that went wrong.
Questions, one word each:
1. Did the screen show the fader's value while it moved? yes/no

State: label i02; nothing sent; device in its factory program; next: pads and strips.
```

- One request: 2 to 3 groups whose messages differ (by the documents, or by kind), about 6 numbered steps.
- Inputs of a device with about 40 controls: about 4 requests.
- Ask early what the device shows by itself (values, pad numbers, pressure): it helps the user confirm.
- Steps name controls by printed legend and position, as the manual figure shows them.
- No assumed start position, no exact count: "to both ends", "right a few clicks".
- Slow and fast turns go in different requests: each label then holds one speed.
- Extra or missing moves: read the summary first; ask again only when the profile depends on it.

### Questions

- One per line, numbered, answerable with one word: yes/no, or a number from a short list.
- Never "what changed?" or "where?": name the expected result and ask whether it happened.
- Example: "Did pad 1 turn red? yes/no".

### Gestures

Word each step for the control as the manual describes it; add the reason when it is not obvious.

| Control as documented | Step | Shows |
|---|---|---|
| Knob or slider with end stops | "Turn knob 1 to both ends, slowly" | Full range |
| Endless knob without detents | "Turn knob 1 slowly right a little, then slowly left a little" | Value or tick per step |
| Endless encoder with detents | "Turn it right a few clicks, then left a few clicks" | Ticks per click, each way |
| Same, fast (next request) | "Spin it quickly right, then quickly left" | Acceleration |
| Fader | "Move fader 1 to both ends" | Full range |
| Button, push encoder | "Press and release <legend> twice" | Momentary or device toggle |
| Pad | "Tap pad 1 softly, then hard; then hold it and press harder" | Velocity, pressure |
| Strip, wheel | "Slide along the whole strip, then let go" | Range, spring back |
| Shift, Fn | "Hold Shift, move <one control of each group>, release" | What Shift changes |
| Bank, program | "Switch to bank B, tap pad 1, switch back to bank A" | Changed messages, reports |
| Documented as sending nothing (octave, hold) | "Press <legend> once" | Confirms nothing reaches the host |

### Outputs

- LEDs: the first and the last of each group; the rest stay `doc` or `script`.
- Colours: off, one full colour per message (red, green, blue); a palette: a few documented entries.
- Ring or LED by value: the control's own message (type, channel, number) with 0, 64, 127.
- Encoder position: send a value, then "Turn knob 1 one step right": did its value continue from there?
- Display: the exact form of the source, ASCII, one short text; host connect first where the source does.

### Modes

- Host connect: send it; log the answer; then the features that need it (display text, LEDs).
- Connect twice in a row only when the source does; else mark the second answer "Not tested".
- Device programs and banks: what the switch sends (a report, a CC); whether control messages change.
- Write the start and stop messages midimap would send in the Modes table of the notes.

### Cleanup

1. Send the disconnect or exit of every mode entered; ask the user to restore the program it was found in.
2. Ask the user: "Is the device as you found it? yes/no".
3. `op('/probe_midi').destroy()`; check that `op('/probe_midi')` is `None`.
4. Copy the log to the probe log path ([files](#files)); drop rows that carry a serial number.

## Step 5: profile

Format: [profile](formats.md#profile).

- Sources: CC (`ch<channel>ctrl<number>`), notes (`ch<channel>n<number>`), pitch bend (`ch<channel>pitch`).
- Channel 1-16, number 0-127; a pitch bend reads 14 bits as 0..1, a `fader`.
- Values are 7 bit; a note off, or a note on with velocity 0, reads as 0.
- A `button` reads on (value above 0) or off; a pad's velocity is dropped.
- Not a source: aftertouch, channel pressure, program change, 14-bit CC pairs, NRPN, SysEx.
- Such controls, and keys of a keyboard, go to "Not in the profile" in the notes.
- A physical control no source token covers is a format gap: name it in the report (item 5), never drop it silently.
- One source per control: a second message of the same control (a Shift or bank variant) goes to the notes.

### Kinds

| Control | `kind` |
|---|---|
| Endless encoder or knob, absolute or relative | `encoder` |
| Knob with end stops, slider, strip (also one that springs back) | `fader`: the host cannot set it, so it waits for pickup |
| Button, pad, footswitch, push of an encoder | `button` |
| Screen | `display` (shows the page number on the panel) |
| Printed control that sends nothing to the host (octave, hold, logo) | `fixed` |
| Empty place a joined control reaches into | `space` |

### Device patterns

| Pattern | Rule |
|---|---|
| Controls on several channels | Never assume one channel; record each group's channel |
| One relative encoder among absolute controls | Its own `encoding`; the driver table's `encoder` for the rest |
| Tick values unequal by direction or speed | Record slow and fast values separately; acceleration may cause them |
| A control the device keeps to itself | `fixed`; its LED is the device's |
| A device Shift that changes what a control sends (Shift + turn = other CC) | Not a midimap Shift layer: profile the unshifted message; the shifted one to the notes; no Shift defaults there |
| Buttons that switch a device bank, sending nothing or only a report | `fixed`; profile the bank the device starts in; the report goes to the notes |
| A documented bank select that writes no memory | `start` may send it to force the profiled bank; note that the buttons still switch |
| A mirror port (Mackie Control, HUI) repeating controls as other messages | Profile the main port once; `exclude` the mirror; it goes to the notes |
| Host mode on another USB port (Windows `MIDIIN2 (<name>)`) | Use that port; record it in the Ports table |
| A host mode only in recent firmware, or one that needs a Python driver | Profile the factory program; host mode in the notes' Modes table; an open question |
| A host mode that answers its enable only on a change | `start`: disable, then enable |
| No message asks positions | A fader is known from its first move; note it |
| A documented feature without explanation | Leave it in "Not tested" |

### Names and order

- Encoders and knobs `k<n>`, faders and sliders `s<n>`, buttons `b<n>`, pads `p<n>`.
- Numbers printed on the device or in the manual name the control: `p1` is the pad numbered 1.
- The grid cell gives the position, also where printed numbers run bottom-up.
- Without printed numbers: reading order, rows top to bottom, each left to right, continuing across rows.
- Controls with a printed function: the legend, lowercase, no spaces (`pageup`, `shift`).
- Unlabeled controls: the manual's name, lowercase, no spaces (`main`, `left1`); else the kind's `<letter><n>`.
- The push of an encoder: its own `button` line, the encoder's name plus `press` (`k1press`, `mainpress`).
- The push takes the cell below its encoder, or right of it when that is taken.
- Encoder and push share a `join` named after the encoder (`k[1-4]` on both lines).
- A uniform row is one line with ranges: `k[1-8]` with `ch1ctrl[13-20]`.
- Line order is the order auto-map (Follow) fills controls of a kind: by the names' numbers.

### Index, layout, defaults

- `index` is the feedback address and the auto-map slot: Follow fills only controls with one.
- With a driver table, feedback goes to the source's type and channel, number `index`.
- Give `index` (usually the source number) to every control Follow should fill, also without LEDs.
- `-` for controls kept for actions (Shift) and for those Follow must skip.
- Grid from the manual's panel figure: `row`, `col` from 1,1 at the top left; the grid cells are `assumed`.
- One column per channel strip; the left or right block gets its own columns.
- A tall fader: `height` over the rows beside it; a wide control: `width`.
- `join`: controls that form one body or one row; `legend`: the printed text.
- `icon`: only a name `web/src/icons.ts` defines; `size`: px of a small square button.
- `default` only for controls with a printed purpose: page arrows `page.previous`, `page.next`.
- Shift: `layer.shift`; with Shift, page arrows `page.first`, `page.last` ([layers](layers.md#defaults)).
- Targets: the actions of [actions.md](actions.md); everything else stays empty.

### Layout rules

- Each track takes the natural size of its controls (`web/src/tracks.ts`); the panel scales them to its window.
- Natural sizes: encoder 108 x 56 px, button and `fixed` 72 x 40, fader 108 x 238, display 72 x 56.
- So the grid sets positions and order; proportions follow the figure only roughly.
- One group of equal controls (knobs, pads): one kind, equal `width` and `height`.
- A row of equal controls: one `join` run, equally wide whatever the columns above ([formats](formats.md#profile)).
- Rows of one group follow each other: no empty row or column between them.
- Small controls under large ones: split the large ones over more columns (MPD218: knobs 3, buttons 2 columns).
- Controls of other natural heights in one row (two button rows beside one pad row): follow the figure's alignment.
- Name each mismatch with the figure in the notes' Layout section and in the report.

### Panel image

Required before the device is called done; no device, no TouchDesigner, no Web MIDI.

1. Page messages: a scratchpad script with `Rig` (`tests/rig.py`) on `MemoryDevice(DEVICES["<id>"])`.
2. In it: bind a few encoders with colours, `rig.start(<profile>)`, `rig.host.flush()`, `rig.surface.end()`.
3. Keep the last `bindings` and `state` of `rig.surface.messages` as JSON.
4. Dev server in `web/`: `node scripts/screenshots/serve.ts 127.0.0.1 <free port>` (strict port).
5. Playwright from the repo's `node_modules`: open `/scripts/screenshots/page.html`.
6. Route its `page.ts` to a module: `mountPanel` (`/src/panel.ts`) on a transport replaying `welcome` and the JSON.
7. PNGs to the scratchpad: 960 x 560, and a viewport of the device's aspect.
8. Stop the server by its PID; check that the port is free.

- Look at each PNG beside the vendor figure; fix the profile until positions and proportions agree.
- Show the user both images side by side; a layout the panel cannot match goes to the report.
- Case (b): copy the folder into the clone's `src/midimap/devices/<id>/` for the render; the clone is deleted after.

## Step 6: driver

Format: [driver table](formats.md#driver-table); port matching: [port detection](device.md#port-detection).

| Device has | Setup |
|---|---|
| Notes and CCs only, no feedback | Driver table with `name` and the port settings |
| Relative encoders, one encoding for all | `encoder` `offset`, `twos` or `signed` |
| LEDs or rings that take a value on the control's own message | `feedback` `value` |
| A host mode entered by fixed messages | `start`, `stop` (repeat, in order): disconnect, then connect |
| An answer or echo to the start | `ready`: its first bytes |
| Colours, display text, feedback on another channel, identity | Python driver |

- Decide from the feedback inventory ([step 2](#layout-and-physical-properties)), before the tables.
- `feedback value`: only LEDs that take the control's own message and show its value.
- Palette or hue values, brightness, RGB, display text: a Python driver; `light` for the kinds in `FLOORS`.
- One LED per control: never `feedback value` beside a `light` on the same LED.
- `FLOORS`: the level-0 brightness stays visible on the device's brightness scale; mark it `assumed`.
- A device that answers its connect: `ready`; lights and text go only after it (the MiniLab lost text sent before).
- Ports: every name per OS of the documents; `exclude` each mirror port that carries the `port` token.

- Numbered mirror or DIN ports (`MIDIIN3`, `MIDIOUT3`): `exclude`. Names no setting can match go in the notes.
- `feedback value` sends the level 0-127: on a palette device that picks palette entries; note it.
- Without `ready` the device counts as ready at once.
- Before writing a Python driver, ask the user (or the lead).
- Without a yes: finish the tables and notes; report what the driver must do.
- Python driver: see [new-device-driver.md](new-device-driver.md).

## Step 7: notes and marks

### Marks

| Mark | Meaning |
|---|---|
| `probed` | Seen on the device in this probe; date and firmware in the notes |
| `doc` | Vendor-published only: documents, firmware source, repo docs, data files (factory presets) |
| `script` | A vendor-shipped DAW script only; the notes name the script and version |
| `community` | Third-party only: forum, script, decoder of a vendor file; link in the notes |
| `assumed` | Inferred: a pattern continued, a grid cell chosen |

- Strength, strongest first: `probed`, `doc`, `script`, `community`, `assumed`.
- A fact confirmed by either of two sources: the stronger mark.
- A fact that needs two sources together: the weaker mark (a vendor file read with a community decoder: `community`).
- A probe that contradicts a document: `probed`, and a line under "Vendor document differs".
- A fact probed on part of a group: the rest stays `doc`.

### Notes

- One file per device; doc style of this repo: bullets and tables, about 100 lines.
- Every row of a table has a `Mark` cell.
- Bytes in hex, two digits, spaced (`F0 7E 7F 06 01 F7`); CC and note numbers in decimal.
- To stay near 100 lines: banks and programs beyond the profiled one get one table row each, no prose.
- One row per group of controls (`Encoders 1-16`), never per control; each fact in one section.
- Examples: the reference devices' notes.

Sections in this order; one without content stays, with "None found" or "Not probed":

| Section | Content |
|---|---|
| `# <Vendor> <Model>` | "Protocol notes of the <Vendor> <Model> for its profile `profile.tsv` and <driver table, driver>." |
| Header lines | Sources: document, version, date read, URL; scripts: name, version; probe date, OS, firmware |
| Header, no hardware | "Not probed: no hardware." |
| `## Ports` | Table `OS, Port, Name, Use, Mark`; exact names per OS; what `port`, `role`, `exclude` cannot express |
| `## Identity` | Request `F0 7E 7F 06 01 F7` on <port>, answer on <port> after <seconds> |
| | Answer bytes; manufacturer id, family, model, version bytes |
| `## Modes` | Table `Mode, Enter, Exit, Answer, Mark`; start and stop midimap sends; what needs the host connect; programs, banks |
| `## Controls` | Table `Controls, Message, Values, Mark`; controls that send nothing to the host; what Shift changes |
| `## Layout` | Table `Row, Columns, Controls`; the figure the grid comes from (document, section, page) |
| `## Encoders` | Encoding; ticks per click slow and fast, each way; host-set position |
| `## Feedback` | Table `Feedback, Message, Result, Mark`; the source of each message form; what the device shows by itself |
| `## Not in the profile` | Controls and messages the profile cannot hold, and why; mirror ports |
| `## Vendor document differs` | `<document statement> -> <what the probe showed>` |
| `## Not tested` | What a later probe should check, with the gesture or message; then the hardware checklist |

- No-hardware path: `## Not tested` ends with a hardware checklist, at most 8 items, most important first.
- Each item: one action and its expected result ("Press X, expect Y"), under a minute.
- Doable with TouchDesigner or the browser demo; order: ready, inputs per group, feedback, stop.
- Also in the notes: the device settings the profile assumes, and how the user restores them.

## Step 8: checks and done

- `uv run python -m tools.profilecheck <profile> --driver <driver table>`, on the hardware path `--log <probe log>`.
- It prints every control with its message in hex (`CC 13 ch 16 (BF 0D)`), index, cell, span and `encoding`.
- Errors: parse errors, a grid cell taken twice, a shared feedback address with `feedback value`.
- Warnings: 1-2 numbers missing in a run, unknown icons, controls without `index`, a shared address.
- Without feedback: controls with an `index`, except the kinds a `driver.py` lights (`FLOORS`).
- With `--log`: received sources missing from the profile, profile sources the log never saw.
- Done: 0 errors; every warning explained in the notes or the report.
- `uv run pytest` passes; it checks every device folder, with its driver table and probe log.
- Case (b), from the clone: `uv run pytest tests/test_conformance.py --devices <project>/devices`.
- With Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- Device test `tests/test_<id>.py`: a driver added to a device with one updates that file.
- A generated trace or catalog test the new driver breaks: report it; edit it only when the user agrees.
- Notes follow the [section table](#notes); every fact has a mark.
- [Panel image](#panel-image) shown to the user beside the figure; mismatches named.
- Hardware path: [cleanup](#cleanup) done, probe log saved.

## Stop and report when

- Done ([step 8](#step-8-checks-and-done)).
- The device's ports are missing, or a midimap COMP uses them.
- TouchDesigner tools fail or answer for another session.
- The device stays in an unexpected state after the recovery steps.
- A Python driver is needed and not agreed ([driver](#step-6-driver)).
- The user says stop, or 12 requests are used: clean up, report what is open.

## Step 9: report

Your last message to the user or the lead, in this order:

1. Files written, with paths.
2. Controls: one row per profile line, ranges kept; columns Control, Kind, Message, Index, Mark (`k[1-8]`, `encoder`, CC 13-20 ch 16, index 13-20, `probed`).
3. Outputs: one row per feedback message type; columns Feedback, Message, Mark (encoder LED colour, `F0 ... <index> <r> <g> <b> F7`, `probed`).
4. Modes: start and stop messages, what the device answers.
5. Not in the profile; vendor document differs; port names, controls and layout the format cannot express; panel image paths.
6. Open questions, numbered; each answerable by the lead or one yes/no question.
7. Checks: `tools.profilecheck` errors and warnings; `pytest` summary, the tests the new driver breaks named.
8. TouchDesigner state: probe COMP destroyed, nothing saved, device program restored; or "no hardware".
9. In a submodule: the two lines of [step 0](#step-0-where-to-work).

A driver for a device already profiled: items 1, 3, 4 and 6-9; item 2 only for profile lines that changed.
