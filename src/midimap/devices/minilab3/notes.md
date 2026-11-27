# Arturia MiniLab 3

Protocol notes of the Arturia MiniLab 3 for its profile `profile.tsv`, driver table `driver.tsv` and driver `driver.py`. Profiled: the DAW program.

Sources (read 2026-11-27):

- User manual 1.0.5, 17 Oct 2022: [arturia.com](https://www.arturia.com/api/download/products/minilab-3/manual/minilab-3_Manual_1_0_5_EN.pdf).
- MIDI Control Center manual for MiniLab 3, 1.14.0, 16 Nov 2022: [copy on fullcompass.com](https://www.fullcompass.com/common/files/85627-MINILAB3MidiControllerManual.pdf).
- Cheat sheet 1.0.0, DAW integration guides 1.0 (Dec 2023): [resources page](https://www.arturia.com/products/hybrid-synths/minilab-3-black/resources).
- FL Studio DAW integration script 1.0.1 (2023-12-01), shipped by Arturia: the only source of the SysEx below (`doc`).
- Layout: front panel figure, user manual section 3.1.
- Probe 2026-11-27, Windows 11, TouchDesigner 2025.33230; identity version bytes `4E 01 01 01`.
- Driver probe 2026-11-27 (labels `d01`-`d03`), same setup: the messages of `driver.py` sent by hand.
- Arturia forum, "SYSEX protocol documentation": [forum.arturia.com](https://forum.arturia.com/t/sysex-protocol-documentation/5746), device not named (`community`).

## Ports

| OS | Port | Name | Use | Mark |
|---|---|---|---|---|
| Windows | in 1, out 1 | `Minilab3` | Every control; LEDs and display | `probed` |
| Windows | in 3 | `MIDIIN3 (Minilab3)` | MCU: faders as pitch bend ch 1-4, encoder and transport as notes | `probed` |
| Windows | in 2, in 4 | `MIDIIN2 (Minilab3)`, `MIDIIN4 (Minilab3)` | Nothing seen | `probed` |
| Windows | out 2-4 | `MIDIOUT2`-`MIDIOUT4 (Minilab3)` | DIN THRU, MCU, ALV in some order; never sent to | `doc` |
| macOS | all | `Minilab3 MIDI`, `DIN THRU`, `MCU`, `ALV` | As above | `doc` |

- Found with `Inport` and `Outport` empty: `port` `Minilab3`, a name without a unit number (unit 0).
- `exclude` `MIDIIN`, `MIDIOUT`: only the plain pair `Minilab3` is tried; the mirror `MIDIIN3` never.
- Not known, so not in `driver.tsv`: names of a second unit; macOS names (no role, no exclude for them).

## Identity

- Request `F0 7E 7F 06 01 F7` on `Minilab3`: the answer comes on `Minilab3` (in) within 2 s; the send time was not logged (`probed`).
- In the driver start (`d01`): the answer 16 ms after the request (`probed`). `driver.py` sets `IDENTIFY`.
- Answer: `F0 7E 7F 06 02 00 20 6B 02 00 04 04 4E 01 01 01 F7` (`probed`). The fields:
  - manufacturer `00 20 6B` (Arturia)
  - family `02 00`
  - model `04 04`
  - version `4E 01 01 01`

## Modes

| Mode | Enter | Exit | Answer | Mark |
|---|---|---|---|---|
| Programs ARTURIA, DAW, User 1-5 | Shift + Prog (pad 3), cycles | Same | `F0 00 20 6B 7F 42 02 00 40 62 <p> F7`: 01 ARTURIA, 02 DAW, 03 a User | `probed` |
| Pad bank A / B | Shift + Pad (pad 2) | Same | `F0 00 20 6B 7F 42 02 00 40 63 <b> F7`: 00 A, 01 B | `probed` |
| DAW connected | `F0 00 20 6B 7F 42 02 02 40 6A 21 F7` | `... 6A 20 F7` | Connect: the bank report, one frame later; disconnect: none | `probed` |

- `start` sends disconnect, then connect; `stop` sends disconnect. `ready` is the bank report.
- Disconnect first: whether connect answers while already connected is not known (`assumed`, as the reference device).
- The connected state allows display text; pad LEDs work without it (`probed`).
- After the disconnect (`d03`): pads and screen dark until a control moves (`probed`).
- Then the device's own state: screen "DAW", every pad white (`probed`).
- Forum: "Arturia Disconnect" `04 01 60 0A 0A 5F 51 00`, then `02 02 40 6A 10`, after the header (`community`, not sent).
- No document gives a host message that selects a program: the user selects DAW with Shift + Prog.
- Found in, and returned to: the DAW program, bank A.
- ARTURIA program: other CCs (knobs 74, 71, 76, 77, 93, 18, 19, 16; faders 82, 83, 85, 17) (`doc`).
- In ARTURIA, knob 1 sent CC 74 (`probed`), and CC 9 came with the Shift gestures (`probed`, unexplained).

## Controls

DAW program, port `Minilab3`, all `probed`:

| Controls | Message | Values | Mark |
|---|---|---|---|
| Knobs 1-8 | CC 86, 87, 89, 90, 110, 111, 116, 117, ch 1 | 0-127, held by the device | `probed` |
| Faders 1-4 | CC 14, 15, 30, 31, ch 1 | 0-127 | `probed` |
| Mod strip | CC 1, ch 1 | 0-127, stays where left | `probed` |
| Main encoder turn | CC 28, ch 1 | Relative: 65 per click right, 62 per click left | `probed` |
| Main encoder press | CC 118, ch 1 | 127 / 0 | `probed` |
| Shift + main encoder turn / press | CC 29 / CC 119, ch 1 | 65 right; 127 / 0 | `probed` |
| Shift | CC 27, ch 1 | 127 / 0 | `probed` |
| Pads 1-8, bank A / B | Notes 36-43 / 44-51, ch 10 | Velocity; poly aftertouch | `probed` |
| Shift + pads 4-8 | CC 105-109, ch 1 | 127 / 0; 109 (Tap) sends the velocity | `probed` |
| Hold, Oct -, Oct + | None | Device functions | `probed` |
| Pitch strip | Pitch bend, ch 1 (`ch1pitch`) | 14 bit, 0-16383; on release back to 8192 (`E0 00 40`) | `probed` |
| Keys | Notes 48-72, ch 1 at the default octave | Velocity | `probed` |

- `pitch`: a `fader` without `index`; it springs back to the middle, so Follow skips it.
- Defaults: Shift is Shift Layer. With Shift held the device turns pads 1-8 into its own functions: no pad notes.

## Layout

From the front panel figure, user manual 3.1, page 5 (`doc`; grid cells `assumed`):

| Row | Columns 1-2 | Column 3 | Columns 4-7 | Columns 8-19 |
|---|---|---|---|---|
| 1 | Shift, Hold | Display | Knobs 1-4 | Faders 1-4, 3 columns each (rows 1-3) |
| 2 | Oct -, Oct + | Main encoder turn `main` (join `main`) | | |
| 3 | Pitch, mod strip (rows 3-4) | Main encoder press `mainpress` | Knobs 5-8 | |
| 4 | | Pad 1 | Pads 2-5 | Pads 6-8, 4 columns each |

- Rows: Shift and knobs 1-4 level; Oct buttons between the knob rows; the strips from knob row 2 to the pad bottoms.
- Pad 1 under display and encoder; pads 2-5 under knobs 1-4; pads 6-8 under the fader block, as wide.
- Pad 6 under fader 1, pad 8 under fader 4, pad 7 between faders 2 and 3: 12 columns, lcm of 3 and 4.
- One physical control, two cells: the encoder's press takes the cell below its turn.
- The panel draws a strip as tall as a fader: rows 3-4 grow, so knob row 2 and pads look taller than on the device.
- Pads 6-8 draw wider than pads 2-5: the fader block is as wide as four knobs on the panel.
- Pad 4's loop symbol has no panel icon.

## Encoders

- Knobs 1-8: endless. The device keeps a value 0-127 and sends it: an absolute `encoder` (`probed`).
- Knobs send 1-2 steps per message by speed; acceleration is a MIDI Control Center setting (`probed`, `doc`).
- Main encoder: detented, relative: `encoding` `offset` in the profile; the knobs keep the table's `absolute`.
- Log, CC 28 right: 65 seven times, 66 once on a fast turn (16 ms after the last): acceleration (`probed`).
- Log, CC 28 left: 62 three times, about 0.25 s apart; never 63. A slow click left is -2 as `offset` (`probed`).
- So a click left moves twice as far as a click right; no other encoding fits 65 and 66 up (`probed`).
- Host-set knob value: the FL script sends `F0 00 20 6B 7F 42 21 10 40 <07-0E> 00 <value> F7` (`doc`, not sent).

## Feedback

| Feedback | Message | Result | Mark |
|---|---|---|---|
| Pad RGB (0-127) | `F0 00 20 6B 7F 42 02 02 16 <id> <R> <G> <B> F7`, id `34`-`3B` = pads 1-8 of bank A | 34 red, 35 green, 3B blue, 34 `00 00 00` off; 34 `13 13 13` dim white, 35 `7F 7F 7F` white | `probed` |
| Pad RGB, bank B and Shift functions | id `44`-`4B`; `54`, `57`-`5B` (metronome, loop, stop, play, record, tap) | Not sent | `doc` |
| Display, two lines | `F0 00 20 6B 7F 42 04 02 60 1F 02 01 00 01 <text> 00 02 <text> 00 F7` | Shown when sent after the connect answer; sent with the connect, the screen kept "DAW" (`d01`, `d02`) | `probed` |
| Display without `1F` field | `F0 00 20 6B 7F 42 04 02 60 01 <text> 00 02 <text> 00 F7` | Black screen until a control moves (not connected) | `probed` |
| Display layouts | `1F 03 01 <value> 00 00`, `1F 04 ...` (value bars), `1F 07 01 <rec> <play> 01 00` (transport) | Not sent | `doc` |

- A program change restores the device's own pad colours (`probed`).
- The device's own screen shows a control's value on touch, and pad id and pressure (`probed`).
- Display text: ASCII; the FL script sends at most 31 characters per line (`doc`).
- `driver.py` `light`: pads 1-8 (index 36-43) to ids 34-3B; `Ledminbutton` 0.15; unbound pads black.
- `driver.py` `title`: line 1 the preset, line 2 the page and its note; each cut at 31 characters.
- The host sends the title after `ready` (the bank report): the order `d02` confirmed.

## Not in the profile

- Shift + main encoder turn (CC 29) and press (CC 119): Shift variants of `main` and `mainpress`.
- A Shift variant needs a cell of its own, and the Shift layer binds on the plain sources only.
- Shift + pads 4-8 (CC 105-109) and bank B (notes 44-51): the same pads as `p1`-`p8`.
- Poly aftertouch of the pads (`A9 <note> <pressure>`), keys: not sources.
- MCU port messages (`MIDIIN3`): a mirror of faders, main encoder and transport.

## Vendor document differs

- None found. The manual gives pad notes as `36 (C1)` (4.4.1) and `36 (C2)` (5.4.4); the probe saw note 36.

## Not tested

- Connect while already connected: does the bank report come again? Send connect twice.
- Host-set knob value: CC 86 with value 64, or the `21 10 40` message; then turn knob 1 one step.
- Pad LED ids of bank B and of the Shift functions; LEDs of Shift, Hold, Oct buttons.
- Display: other layouts; whether a 31-character line fits the screen.
- Forum "Arturia Disconnect" at the stop: does it restore the device's own lights at once?
- Main encoder: Shift + turn left, fast turns.
- Ports: roles of `MIDIIN2`, `MIDIIN4`; which `MIDIOUT` is DIN THRU; macOS names.
- ARTURIA and User programs beyond knob 1; CC 9; a pedal.
