# Launch Control XL 3

Protocol notes of the Novation Launch Control XL 3 for the driver `lcxl3` and its profile `profile.tsv`. Source: Novation programmer's reference v1.0, and a probe of the device (marked "probed").

## Ports (Windows)

| Port | Name | Use |
|---|---|---|
| 1 | `LCXL3 1 MIDI` | Custom modes |
| 2 | `MIDIIN2 (LCXL3 1 MIDI)`, `MIDIOUT2 (LCXL3 1 MIDI)` | DAW mode: the port the driver uses |
| 3, 4 | `MIDIOUT3`, `MIDIOUT4` | DIN outputs |

- `MIDIIN2` / `MIDIOUT2` is the Windows name of a device's second port. A number after the name is the list position and changes.
- Confirm the port with the handshake: the device echoes the enable message (probed).
- Detection (port settings of `driver.tsv`): token `LCXL3`, roles `MIDIIN2`/`MIDIOUT2` then `DAW`, `MIDIOUT3`/`MIDIOUT4` excluded: gear on the DIN outputs would get the start ([device](../../../../docs/device.md#port-detection)).
- `DAW` is the expected macOS name: not verified.
- Assumed, as the fake XL3 models it: only the DAW port answers the enable message. Not probed.

## DAW mode

- Enable `9F 0C 7F`, disable `9F 0C 00`. No DIN output while enabled.
- Mode report: `B6 1E <mode>` and `B6 1F <mode>` together (probed). 1 = DAW Mixer, 2 = DAW Control, 6-9 = Custom 1-4, 18-29 = Custom 5-16.
- SysEx header: `F0 00 20 29 02 15`.

## Identity (probed)

- Request `F0 7E 7F 06 01 F7` on the DAW port: the answer comes one frame later on `MIDIIN2`.
- Answer: `F0 7E 00 06 02 00 20 29 48 01 00 01 01 02 0C 1B F7` (Novation, family `48 01`).
- midimap asks every 2 s to see another host ([device](../../../../docs/device.md#another-host)).

## Controls (probed)

| Controls | Message |
|---|---|
| Encoders, rows 1-3 | CC 13-36, channel 16 |
| Faders | CC 5-12, channel 16 |
| Button rows 1 and 2 | CC 37-44, 45-52, channel 1; 127 on press, 0 on release |
| Left buttons, left to right, top to bottom | CC 106, 107, 103, 102, 118, 116, channel 1 |
| Solo/Arm, Mute/Select | CC 65, 66, channel 1 |
| Novation button | CC 104, channel 1; no LED |
| Shift | CC 63, channel 7; LED owned by the device |
| Mode | No control message; sends the mode report; LED owned by the device |

- Button names in `profile.tsv` follow the press order and the product photo: Page up / down, Track left / right, Record above Play.
- Defaults (`default`): Shift is Shift Layer; Page up / down change pages, first / last with Shift; Track left / right step the layer with Shift ([layers](../../../../docs/layers.md#defaults)).

## Layout

Grid of `profile.tsv` (`row`, `col`), from the product photo. Columns 1-2: the left block; columns 3-10: the eight strips.

| Row | Left block | Strips |
|---|---|---|
| 1 | Display | Encoders 1-8 |
| 2 | Page up, Page down | Encoders 9-16 |
| 3 | Track left, Track right | Encoders 17-24 |
| 4-7 | Record, Play, Shift, Mode (one per row) | Faders (row 4, drawn over rows 4-7) |
| 8 | Solo/Arm, `novation` | Buttons 1-8 |
| 9 | Mute/Select | Buttons 9-16 |

- `novation` (CC 104) is placed on the small square next to Solo/Arm: an assumption.
- Display and Mode are no controls and have no line.
- Spans and sizes: `width`, `height`, `size` of `profile.tsv` ([formats](../../../../docs/formats.md#profile)).

## Encoders

- Absolute by default. `BF <index> <value>` from the host sets the position; the next turn continues from it (probed).
- Relative per row: `B6 45 7F`, `B6 48 7F`, `B6 49 7F` (rows 1-3), `00` = absolute. Relative CC = index + 64 (77-100), channel 16; value 64 + ticks: 65 per clockwise tick, 63 per counter-clockwise tick, one message per tick (probed on row 2).
- LED addressed by the absolute index in both modes.

## Feedback

| Feedback | Message |
|---|---|
| RGB (0-127 each) | `F0 00 20 29 02 15 01 53 <index> <R> <G> <B> F7` |
| Display config | `F0 00 20 29 02 15 04 <target> <config> F7` |
| Display text | `F0 00 20 29 02 15 06 <target> <field> <text> F7` |

- RGB works on encoders, the 16 row buttons, the six left buttons, Solo/Arm and Mute/Select (probed).
- Display targets: 5-36 = the temporary display of a fader or encoder (its index), `35` hex = stationary, `36` hex = overlay.
- Config: bit 6 = show on change, bit 5 = show on touch, bits 0-4 = arrangement. `00` cancels, `7F` shows the display with its contents.
- Arrangements: 1 = name and text value (fields 0, 1); 2 = title, name, value (fields 0-2); 3 = title and 8 names; 4 = name and numeric value (default).
- Text: ASCII 20-7E hex. Per-encoder text with config `61` hex and the stationary display with arrangement 2 work (probed).
- Bitmap: `F0 00 20 29 02 15 09 <target> <1216 bytes> 7F`, targets `20` hex (stationary), `21` hex (temporary); 128x64, 7 bits per byte.

## Feature controls

- CC on channel 7 (`B6`) to the DAW port: 30 mode select, 69/72/73 relative rows, 70 fader pickup, 71 touch events, 111 LED brightness, 112 screen brightness, 113 display timeout (0-99, 1/10 s), 121 encoder curve.
- Touch events (`B6 47 7F`): `BE <index> 7F` / `00` on channel 15. Motion-based: on with the first value, off about 80 ms after the last (probed). Not used.

## Not tested

- SysEx rate, text length per field, bitmap, palette colours (`B0 <index> <colour>`), fader pickup feature, DAW Mixer against DAW Control.
