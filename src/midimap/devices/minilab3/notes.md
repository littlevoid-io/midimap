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
- Connect while connected: the bank report comes again (`probed`, 2026-11-28); `start` keeps the disconnect first.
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
| Shift + main encoder turn / press | CC 29 / CC 119, ch 1 | 65 right, 62 left; 127 / 0 | `probed` |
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

| Rows | Columns 1-4 | Columns 5-6 | Columns 7-14 | Columns 15-38 |
|---|---|---|---|---|
| 1-2 | Shift, Hold (row 1); Oct -, Oct + (row 2) | Display | Knobs 1-4, 2 columns each | Faders 1-4, 6 columns each (rows 1-4) |
| 3-4 | Pitch, mod strip (rows 3-6) | `main`, `mainpress` (join `main`) | Knobs 5-8 | |
| 5-6 | | Pads 1-8 (join `pads`), columns 5-38 | | |

- Six half rows: a knob row, the display and the pads are two high, a button one, a fader and a strip four.
- The grid as the user asked on the panel: knob rows and pad row equally high, turn and press side by side in one cell.
- Pads: one run, drawn equally wide ([join](../../../../docs/formats.md#profile)); their `width` only sets the columns covered.
- Device: the Oct buttons sit between the knob rows; the panel puts both button rows beside knob row 1.
- Pad 4's loop symbol has no panel icon.

## Encoders

- Knobs 1-8: endless. The device keeps a value 0-127 and sends it: an absolute `encoder` (`probed`).
- Knobs send 1-2 steps per message by speed; acceleration is a MIDI Control Center setting (`probed`, `doc`).
- Main encoder: detented, relative: `encoding` `offset` in the profile; the knobs keep the table's `absolute`.
- `driver.py` `input`: values up to 63 count from 63 (62 is one click left, 61 two); `offset` reads the rest.
- Log, CC 28 right: 65 seven times, 66 once on a fast turn (16 ms after the last): acceleration (`probed`).
- Log, CC 28 left: 62 three times, about 0.25 s apart; never 63 (`probed`).
- Fast turns (2026-11-28): right 65, 65, then 66 many times; left 62, 62, then 61 many times (`probed`).
- So 65 / 62 are one click, 66 / 61 two: the values sit around 63.5, not 64 (`probed`).
- Host-set knob value: `F0 00 20 6B 7F 42 21 10 40 <07-0E> 00 <value> F7` (`doc`: FL script).
- Id 07 with value 64: knob 1 then sent 65, 66 on a turn right (`probed`); ids 08-0E `doc`.
- `driver.py` `position`: the host sets the knobs, so a bound knob goes on from the parameter's value.

## Feedback

| Feedback | Message | Result | Mark |
|---|---|---|---|
| Pad RGB (0-127) | `F0 00 20 6B 7F 42 02 02 16 <id> <R> <G> <B> F7`, id `34`-`3B` = pads 1-8 of bank A | 34 red, 35 green, 3B blue, 34 `00 00 00` off; 34 `13 13 13` dim white, 35 `7F 7F 7F` white | `probed` |
| Pad RGB, bank B | id `44`-`4B` | All eight red in bank B | `probed` |
| Pad RGB, Shift functions | id `57`-`5B` (loop, stop, play, record, tap); `54` (metronome) | Pads 4-8 green with Shift held; `54`: nothing seen | `probed` |
| Display, two lines | `F0 00 20 6B 7F 42 04 02 60 1F 02 01 00 01 <text> 00 02 <text> 00 F7` | Shown when sent after the connect answer; sent with the connect, the screen kept "DAW" (`d01`, `d02`) | `probed` |
| Display without `1F` field | `F0 00 20 6B 7F 42 04 02 60 01 <text> 00 02 <text> 00 F7` | Black screen until a control moves (not connected) | `probed` |
| Display layouts | `1F 03 01 <value> 00 00`, `1F 04 ...` (value bars), `1F 07 01 <rec> <play> 01 00` (transport) | Not sent | `doc` |

- A program change restores the device's own pad colours (`probed`).
- The device's own screen shows a control's value on touch, and pad id and pressure (`probed`).
- Display text: ASCII; the FL script sends at most 31 characters per line (`doc`).
- The screen shows 21 characters of line 1 and 16 of line 2, in larger type; the rest is cut, no scrolling (`probed`).
- Probe text: `A`-`Z`, `1`-`5` and `a`-`z`, `6`-`0`; whether the type is proportional is not known.
- `driver.py` `light`: pads 1-8 (index 36-43) to ids 34-3B; `Ledminbutton` 0.15; unbound pads black.
- `driver.py` `title`: line 1 the preset, cut at 21 characters; line 2 the page and its note, cut at 16.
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

- Pad LED id `54`; LEDs of Shift, Hold, Oct buttons; host-set value of knobs 2-8.
- Display: other layouts; lines of wide characters only (`W`, `M`).
- Forum "Arturia Disconnect" at the stop: does it restore the device's own lights at once?
- Ports: roles of `MIDIIN2`, `MIDIIN4`; which `MIDIOUT` is DIN THRU; macOS names.
- ARTURIA and User programs beyond knob 1; CC 9; a pedal.
