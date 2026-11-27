# DJ TechTools Midi Fighter Twister

Protocol notes of the DJ TechTools Midi Fighter Twister for its profile `profile.tsv` and driver table `driver.tsv`. Profiled: the factory settings, bank 1. Not probed: no hardware.

Sources (read 2026-11-27):

- User Guide, Ver 2026.11.20: [Google Drive](https://drive.google.com/file/d/0B-QvIds_FsH3Z0ZLT041VnZfOTA/view), linked from the [setup page](https://store.djtechtools.com/pages/midi-fighter-setup/midi-fighter-twister).
- Firmware source and `doc/NativeMode.md`, DJ TechTools, commit `782f953` "20260824": [GitHub](https://github.com/DJ-TechTools/Midi_Fighter_Twister_Open_Source). Vendor-published: marked `doc`.
- Layout: "Fig 1 Hardware Naming Convention", user guide page 5.
- Physical feel: [Cycling '74 hardware overview](https://cycling74.com/articles/hardware-overview-midi-fighter-twister) (`community`).

## Ports

| OS | Port | Name | Use | Mark |
|---|---|---|---|---|
| all | in 1, out 1 | `Midi Fighter Twister` (USB product string) | Every control; rings and RGB | `doc` |
| all | in 1, out 1 | `Midi Fighter Twister 2`-`4` | Device number 2-4 (Setup Mode), other USB product id | `doc` |
| macOS | out | `MFU Twister MCU` | Created by the Midi Fighter Utility for its Mackie display; not the device | `doc` |

- One USB MIDI port pair; no DIN port. `port` `Midi Fighter Twister`: unit 0, or the device number.
- Windows names of a second unit with the same device number (`2- Midi Fighter Twister`) are `assumed`.

## Identity

- Request `F0 7E 7F 06 01 F7`; the firmware answers on the same port (`doc`, firmware source; delay not known).
- Answer: `F0 7E 7F 06 02 00 01 79 05 00 01 00 <yy> <yy> <mm> <dd> F7` (`doc`). The fields:
  - manufacturer `00 01 79` (DJ TechTools)
  - family `05 00`, model `01 00`
  - version: the firmware date in hex digits, `20 26 08 24` for 2026-08-24
- The driver does not use the identity: the generic driver has no `IDENTIFY`.

## Modes

| Mode | Enter | Exit | Answer | Mark |
|---|---|---|---|---|
| Bank 1-4 (1-8 in 8-bank mode) | `B3 <bank-1> 7F`; side buttons left 2 / right 2 | Another bank | On a side button: `B3 <old> 00`, then `B3 <new> 7F`; none on the host message | `doc` |
| Shift pages A, B | A side button set to Shift Page (not factory) | Release / press again | None | `doc` |
| Sequencer (4-bank mode) | Both middle side buttons together | Same | Not documented | `doc` |
| Native mode (firmware 2026-08-24) | `F0 00 01 79 06 00 01 F7`; both bottom side buttons together | `F0 00 01 79 06 00 00 F7`; same combo | None | `doc` |
| Setup Mode | Bottom right side button held at power-up | Save or discard encoder | Restart | `doc` |

- `start`: `B3 00 7F` selects bank 1, the bank of the profile. No `stop`; no answer, so no `ready`.
- Banks 2-8 send encoder CC 16-127 and switch CC 16-127 (16 per bank), side buttons CC 14-55: not in the profile.
- Found in: not probed. The device keeps its bank; midimap leaves it in bank 1.
- Native mode (`doc/NativeMode.md`): knobs `B0 <0-15> 64+ticks`, presses `B1 <0-15> 7F/00`, side buttons `B2 <0-5> 7F/00`; rings `B0 <0-15> <value>`; RGB, ring style and detent only by SysEx.
- Native mode settings are lost on disconnect. Its toggle combo is marked "verify on hardware" in the source.

## Controls

Factory settings, bank 1:

| Controls | Message | Values | Mark |
|---|---|---|---|
| Encoders 1-16 turn | CC 0-15, ch 1 | 0-127, held by the device | `doc` |
| Encoders 1-16 push | CC 0-15, ch 2 | 127 / 0 (CC Hold) | `doc` |
| Left side 1, 3; right side 1, 3 | CC 8, 10; 11, 13, ch 4 | 127 / 0 (CC Hold) | `doc` |
| Left side 2, right side 2 | None: bank down, bank up | Bank report on ch 4 | `doc` |

- Side buttons change CC with the bank ("Bank Side Buttons" on by default): bank `n` adds `6 x (n-1)`.
- Encoder type, switch action, channels and numbers are editable per encoder and bank in the Utility.
- No defaults in the profile: no control has a printed function.

## Layout

From Fig 1 (`doc`; grid cells `assumed`):

| Row | Column 1 | Columns 2-5 | Column 6 |
|---|---|---|---|
| 1, 3, 5, 7 | Left side 1-3 at rows 3, 4, 5 | Encoders 1-4, 5-8, 9-12, 13-16 | Right side 1-3 at rows 3, 4, 5 |
| 2, 4, 6, 8 | | Push of the encoder above: `k<n>press`, join `k<n>` | |

- Each push sits under its encoder: its RGB segment is at 6 o'clock of the encoder.
- Side buttons are on the left and right faces of the case, three per side, beside encoder rows 2-3.
- Encoders: endless, smooth, no clicks (`community`); push click on every encoder (`doc`).
- No printed legends or icons.

## Encoders

- Absolute: the device keeps a value 0-127 and sends it (`doc`).
- A host `B0 <n> <value>` sets the value and ring; the next turn continues from it, except while turning (`doc`, firmware).
- Steps per turn: Sensitivity `360`, `Responsive` (3/4 turn for the range), `Velocity Sensitive` (`doc`).
- Center detent and dead zones at 0 and 127 are virtual, set in the Utility (`doc`).
- Relative type `Enc 3FH/41H`: 65 clockwise, 63 counter-clockwise per step (`doc`; not the factory type).

## Feedback

| Feedback | Message | Result | Mark |
|---|---|---|---|
| Ring position | `B0 <0-15> <value>` | Ring shows the value | `doc` |
| RGB segment | `B1 <0-15> <value>` | 0 inactive colour, 127 active colour, else a palette colour | `doc` |
| RGB animation | `B2 <0-15> <value>` | 1-8 strobe, 9-16 pulse, 17-47 brightness, 127 rainbow | `doc` |
| Ring animation | `B5 <0-15> <value>` | 49-56 strobe, 57-64 pulse, 65-95 brightness | `doc` |
| Bank | `B3 <0-7> 7F` | Selects bank 1-8 | `doc` |

- `feedback value` sends ring positions and 0 / 127 to the pushes: inactive / active colour.
- A push position between 1 and 126 picks a palette colour (Classic hue map or Extended palette).
- Side buttons have no LED: their feedback (`B3 08`-`B3 0D`) is ignored by the firmware (`doc`, firmware).
- Animations run on a MIDI clock when one arrives, else at 120 BPM.

## Not in the profile

- Encoder and push messages of banks 2-8; side button CCs of banks 2-8.
- Shift encoder values (ch 5), Super Knob secondary CC, Shift Page notes (ch 4, notes 32-63).
- Bank reports (`B3 <0-7> 00/7F`): device state, not controls.
- Mackie Control types (14-bit faders as pitch bend, V-Pots, buttons as notes): not factory.
- Program Change encoder type, sequencer (ch 8).
- Native mode: relative encoders on other channels; a Python driver for RGB by SysEx.

## Vendor document differs

- Not probed. Between the sources:
  - Guide: RGB values 1-126 pick colours. Firmware: 126 and 127 give the active colour.
  - Guide page 7 numbers channels 1-16; page 39 and Appendix 1 0-15. Profile channels are 1-16.
  - Guide: no native mode. Firmware 2026-08-24 has it.

## Not tested

- Port names on Windows and macOS; a second unit.
- Identity: answer bytes and delay; the firmware date of the unit.
- Turn encoder 1: CC 0 ch 1, values 0-127; steps per turn; push: CC 0 ch 2, 127 / 0.
- Left 1, left 3, right 1, right 3: CC 8, 10, 11, 13 ch 4; left 2 / right 2: bank reports.
- `B0 00 40`: ring at half; then turn encoder 1: continues from 64.
- `B1 00 7F`, `B1 00 00`, `B1 00 40`: active, inactive, palette colour.
- `B3 00 7F` in bank 2: back to bank 1, any answer, bank animation.
- Both bottom side buttons: does native mode toggle on this unit's firmware.
- Sleep timer (60 min rainbow) while midimap sends feedback.
