# DJ TechTools Midi Fighter Twister

Protocol notes of the DJ TechTools Midi Fighter Twister for its profile `profile.tsv`, driver table `driver.tsv` and driver `driver.py`. Profiled: the factory settings, bank 1. Not probed: no hardware.

Sources (read 2026-11-27, again 2026-11-28):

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
- `MFU Twister MCU` lacks the token: never a candidate, no `exclude` needed.
- Windows names of a second unit with the same device number (`2- Midi Fighter Twister`) are `assumed`.

## Identity

- Request `F0 7E 7F 06 01 F7`; the firmware answers on the same port (`doc`, firmware source; delay not known).
- Answer: `F0 7E 7F 06 02 00 01 79 05 00 01 00 <yy> <yy> <mm> <dd> F7` (`doc`). The fields:
  - manufacturer `00 01 79` (DJ TechTools)
  - family `05 00`, model `01 00`
  - version: the firmware date in hex digits, `20 26 08 24` for 2026-08-24
- `driver.py` leaves `IDENTIFY` off until a probe confirms the answer.

## Modes

| Mode | Enter | Exit | Answer | Mark |
|---|---|---|---|---|
| Bank 1-4 (1-8 in 8-bank mode) | `B3 <bank-1> 7F`; side buttons left 2 / right 2 | Another bank | On a side button: `B3 <old> 00`, then `B3 <new> 7F`; none on the host message | `doc` |
| Shift pages A, B | A side button set to Shift Page (not factory) | Release / press again | None | `doc` |
| Sequencer (4-bank mode) | Both middle side buttons together | Same | Not documented | `doc` |
| Native mode (firmware 2026-08-24) | `F0 00 01 79 06 00 01 F7`; both bottom side buttons together | `F0 00 01 79 06 00 00 F7`; same combo | None | `doc` |
| Setup Mode | Bottom right side button held at power-up | Save or discard encoder | Restart | `doc` |

- `start`: `B3 00 7F` selects bank 1, the bank of the profile. No answer, so no `ready`: ready at once.
- `stop` (`driver.py`): per encoder `B1 <n> 00` (own colours) and `B2 <n> 00` (no animation).
- Banks 2-8 send encoder CC 16-127 and switch CC 16-127 (16 per bank), side buttons CC 14-55: not in the profile.
- Native mode (`doc/NativeMode.md`): knobs `B0 <0-15> 64+ticks`, presses `B1 <0-15> 7F/00`, side buttons `B2 <0-5> 7F/00`; RGB only by SysEx.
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
- Guide and Utility number channels 0-15 in places: profile channels are 1-16 (guide page 25).
- No defaults in the profile: no control has a printed function.

Settings the user keeps at their factory values (Midi Fighter Utility); `driver.py` relies on them:

- Encoder MIDI type CC, switch action CC Hold, channels 1 / 2, numbers 0-15 in bank 1.
- System channel 4; Button animation channel 3; Encoders animation channel 6 (guide page 25).
- Color Map Classic (`DEF_COLOR_MAP` 0, firmware); with Extended the hue values pick other colours.
- No hardware reset by midimap: a changed setting is restored with the Utility (Tools > Factory Reset).

## Layout

From Fig 1 (`doc`; grid cells `assumed`):

| Row | Column 1 | Columns 2-5 | Column 6 |
|---|---|---|---|
| 1, 3, 5, 7 | Left side 1-3 at rows 3, 4, 5 | Encoders 1-4, 5-8, 9-12, 13-16 | Right side 1-3 at rows 3, 4, 5 |
| 2, 4, 6, 8 | | Push of the encoder above: `k<n>press`, join `k<n>` | |

- Each push sits under its encoder: its RGB segment is at 6 o'clock of the encoder.
- Fig 1: side 1 level with encoder row 2, side 2 between rows 2 and 3, side 3 level with row 3.
- Side buttons are on the left and right faces of the case; the panel puts them in the outer columns.
- Encoders: endless, smooth, no clicks (`community`); push click on every encoder (`doc`).
- No printed legends or icons. The panel draws encoder and push as one body, 4 x 4 of equal size.

## Encoders

- Absolute: the device keeps a value 0-127 and sends it (`doc`).
- A host `B0 <n> <value>` sets the value and ring; the next turn continues from it, except while turning (`doc`, firmware).
- Steps per turn: Sensitivity `360` (factory), `Responsive` (3/4 turn), `Velocity Sensitive` (`doc`).
- Center detent and dead zones at 0 and 127 are virtual, set in the Utility (`doc`).
- Relative type `Enc 3FH/41H`: 65 clockwise, 63 counter-clockwise per step (`doc`); `encoder offset` would read it. Not factory.

## Feedback

| Feedback | Message | Result | Mark |
|---|---|---|---|
| Ring position | `B0 <0-15> <value>` | Value and ring | `doc` |
| RGB colour | `B1 <0-15> <value>` | 0 inactive colour, 127 active colour, 1-125 Classic hue scale | `doc` |
| RGB animation | `B2 <0-15> <value>` | 0 none, 1-8 gate, 9-16 pulse, 17-47 brightness 0 (off) to 30, 127 rainbow | `doc` |
| Ring animation | `B5 <0-15> <value>` | 49-56 gate, 57-64 pulse, 65-95 brightness | `doc` |
| Bank | `B3 <0-7> 7F` | Selects bank 1-8 | `doc` |

- Classic hue scale (guide page 6): 1 blue, then cyan, green, yellow, red, magenta, back to blue at 126.
- `driver.py` `position`: the ring of a bound encoder, `B0 <n> <value>`, when the host moves it.
- `driver.py` `light`: the encoder's binding colour as hue `B1`, its brightest channel as `B2` 17-47.
- Hue value: `1 + 124 x ((240 - hue) mod 360) / 360`; linear along the scale (`assumed`).
- White and greys (saturation below 0.25): the active colour (`B1 <n> 7F`); the Classic scale has no white.
- Unbound encoder: `B2 <n> 11`, brightness 0. `Ledminencoder` default 0.5: step 15, "Mid".
- A colour override holds while the push is pressed: presses show no colour change (`doc`, firmware).
- Pushes and side buttons get no feedback: the RGB segment shows the encoder; side buttons have no LED.
- Animations run on a MIDI clock when one arrives, else at 120 BPM.

## Not in the profile

- Encoder and push messages of banks 2-8; side button CCs of banks 2-8.
- Shift encoder values (ch 5), Super Knob secondary CC, Shift Page notes (ch 4, notes 32-63).
- Bank reports (`B3 <0-7> 00/7F`): device state, not controls.
- Mackie Control types (14-bit faders as pitch bend, V-Pots, buttons as notes): not factory.
- Program Change encoder type, sequencer (ch 8).
- Native mode: relative encoders on other channels; RGB by SysEx.

## Vendor document differs

- Not probed. Between the sources:
  - Guide: RGB values 1-126 pick colours. Firmware: 126 and 127 give the active colour.
  - Guide page 7 numbers channels 1-16; page 39 and Appendix 1 0-15. Profile channels are 1-16.
  - Guide: RGB brightness 17 is "Off". Firmware: its lowest dimming step, not dark.
  - Guide: no native mode. Firmware 2026-08-24 has it.

## Not tested

- Port names on macOS and Linux; a second unit; identity answer bytes and delay.
- Steps per turn; Sleep timer (60 min rainbow) while midimap sends feedback.
- Both bottom side buttons: does native mode toggle on this unit's firmware.

Hardware checklist, most important first (TouchDesigner or the browser demo, `Driver` `auto`):

1. Plug in: status `ready`, device name Midi Fighter Twister; the device shows bank 1.
2. Turn encoder 1: `k1` moves on the panel, 0-127 over one full turn.
3. Bind `k1` to a parameter, colour red: the RGB segment of encoder 1 turns red; unbound segments go dark.
4. Bind `k2` white: segment 2 shows the active colour (green-cyan at factory), not white.
5. Turn `k1` from 0 to 127: the red segment goes from mid to full brightness; check that mid is visible.
6. Change the parameter in the host: ring 1 follows; the next turn continues from there.
7. Bind `k1press`, `left1` as toggles; press each: one flip per press. Left side 2 changes the bank.
8. Set `Active` off: every segment returns to its own colours and brightness.
