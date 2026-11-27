# Akai Professional MPD218

Protocol notes of the Akai Professional MPD218 for its profile `profile.tsv` and driver table `driver.tsv`. Profiled: program 1 (`chroma10`), control bank A, pad bank A.

Sources (read 2026-11-27):

- User guide 1.0: [cdn.inmusicbrands.com](https://cdn.inmusicbrands.com/akai/attachments/MPD218/MPD218-UserGuide-v1.0.pdf), read from a copy at [library.yorku.ca](https://library.yorku.ca/ds/wp-content/uploads/2024/09/MPD218-UserGuide-v1.0.pdf).
- Factory presets, 9 `.mpd218` files dated 2022-04-29: [MPD218-FactoryPresets.zip](https://cdn.inmusicbrands.com/akai/MPD218-FactoryPresets.zip). Values are vendor data (`doc`); field meanings come from the community layout below.
- Bitwig scripts "MPD2 Series v1.0.2" (`MPD218.control.js` 1.0.2, Bitwig program documentation 1.0, `MPD218-Bitwig-Preset.mpd218`): [zip on cdn.inmusicbrands.com](https://cdn.inmusicbrands.com/akai/MPD218/MPD2Seriesv1.0.2.zip_1a67b95b5f13097447d8d3a771d8a77a.zip).
- Community: [mungewell/mpd-utils](https://github.com/mungewell/mpd-utils): preset file layout, preset dump request, global memory map.
- Not found: the "MPD218 Preset Documentation" the user guide names; no programmer's reference or MIDI implementation chart exists.
- Layout: Features figure, user guide page 4. Firmware 1.12 is the latest updater on the vendor CDN.
- No probe: no hardware.

## Ports

| OS | Port | Name | Use | Mark |
|---|---|---|---|---|
| Windows | in 1, out 1 | `MPD218` | Every control | `script` |
| macOS | in 1, out 1 | `MPD218 Port A` | Every control | `script` |
| Linux | in 1, out 1 | `MPD218 MIDI 1` (ALSA) | Every control | `community` |

- One USB MIDI port each way; no DIN ports (`doc`, specifications).
- `port` `MPD218`: the Windows name has no unit number; detection must accept a token without one (`core/candidates.py`).

## Identity

- Not probed. Answer expected on `MPD218` with manufacturer `47` (Akai) (`assumed`).
- Model byte `34`: the header of the preset files, `F0 47 00 34` (`doc`). Family and version bytes unknown.

## Modes

| Mode | Enter | Exit | Answer | Mark |
|---|---|---|---|---|
| Programs 1-16 | Hold Prog Select, press pad 1-16 | Same | Unknown | `doc` |
| Control bank A / B / C | Ctrl Bank, cycles; LEDs A, B, C | Same | None documented | `doc` |
| Pad bank A / B / C | Pad Bank, cycles; LEDs A, B, C | Same | None documented | `doc` |
| iOS power | Hold Note Repeat while powering on | Power off | - | `doc` |

- No host mode, no start or stop message: the driver table has none.
- Factory programs 1-9 (vendor zip): chroma10, CMajPads, Chroma2, Chroma1, MPC_Pads, AMinPads, ProgChng, PolyPads, ProgBank (`doc`).
- Programs 1-9 share the knob setup below; pads differ (scales, MPC layout, program changes in 7 and 9) (`doc`).
- While Prog Select or NR Config is held, pads send nothing (`doc`).
- Preset dump request `F0 47 00 34 12 00 01 <preset> F7` (`community`): undocumented, not for the driver.

## Controls

Program 1 (`chroma10`), bank A unless named:

| Controls | Message | Values | Mark |
|---|---|---|---|
| Knobs 1-6, bank A | CC 3, 9, 12, 13, 14, 15, ch 1 | 0-127, held by the device | `doc` |
| Knobs 1-6, bank B / C | CC 16-21 / CC 22-27, ch 1 | 0-127 | `doc` |
| Pads 1-16, bank A | Notes 36-51, ch 10, printed pad order | Velocity; channel pressure | `doc` |
| Pads 1-16, bank B / C | Notes 52-67 / 68-83, ch 10 | Velocity; channel pressure | `doc` |
| Ctrl Bank, Pad Bank, Prog Select, NR Config, Full Level, Note Repeat | None | Device functions | `assumed` |

- Pad trigger: momentary in all factory programs (`doc`); release message (note off or velocity 0): `assumed`.
- Full Level: pads send velocity 127. Note Repeat: held pads retrigger at Time Division (`doc`).
- Channel byte of the preset file is 1-based: Bitwig preset ch 2, 3 reads as `B1`, `B2` in its script (`script`).
- Knob value 0-127 is kept per knob across program changes (`community`).

## Layout

From the Features figure, user guide page 4 (`doc`; grid cells `assumed`):

| Row | Columns 1-3 | Columns 4-7 |
|---|---|---|
| 1 | Knob 1, -, Knob 2 | Pads 13-16 (`p1`-`p4`) |
| 2 | Knob 3, -, Knob 4 | Pads 9-12 (`p5`-`p8`) |
| 3 | Knob 5, -, Knob 6 | Pads 5-8 (`p9`-`p12`) |
| 4 | Ctrl Bank, Prog Select, Pad Bank | Pads 1-4 (`p13`-`p16`) |
| 5 | Full Level, NR Config, Note Repeat | |

- Pad names follow reading order; the printed pad number is the legend (`Pad 13` on `p1`).
- On the device pads 1-4 sit level with both button rows; the grid gives them row 4.
- Bank LEDs A, B, C sit above Ctrl Bank and Pad Bank; secondary pad legends (1/4 ... Tap Tempo) are NR Config functions.

## Encoders

- Knobs: "360° potentiometers" (`doc`): endless, profiled as absolute `encoder`. Detents unknown.
- Factory programs: type CC, range 0-127 (`doc`): absolute; the driver table keeps `encoder` `absolute`.
- Editor types: CC, Aftertouch, Inc/Dec 1 (NRPN data increment/decrement), Inc/Dec 2 (CC, `01` right, `7F` left) (`community`).
- Inc/Dec 2 is `twos`; the vendor Bitwig preset uses it on ch 2 and 3 (`script`).
- Host-set knob value: no message documented; a knob jumps from its own value on the next turn.

## Feedback

| Feedback | Message | Result | Mark |
|---|---|---|---|
| Pad backlight (red) | None documented | Device's own | `doc` |
| Bank LEDs A-C, Full Level LED | None documented | Device's own | `doc` |

- The vendor Bitwig script sends nothing to the MPD218; its pad SysEx (`F0 47 00 <35|36> 31 ...`) is for MPD226/MPD232 (`script`).
- Pad LED states live in global memory, writable by SysEx (`community`): a memory write, never used.
- Driver table: `feedback` `none`. The profile `index` only sets auto-map slots.

## Not in the profile

- Knob banks B and C (CC 16-27), pad banks B and C (notes 52-83): bank variants of `k1`-`k6`, `p1`-`p16`.
- Pad channel pressure (`D9 <pressure>`); poly aftertouch in programs 5 and 8: not sources.
- Program changes of pads in programs 7 and 9: not sources.
- The six buttons: device functions, `fixed`.

## Vendor document differs

- None found. Not probed.

## Not tested

- Port names on this host; identity answer bytes and delay (`F0 7E 7F 06 01 F7`).
- Program in use at power-on; whether a program change sends a message.
- Knobs: values 0-127 per turn, detents, end at 0 and 127, steps per message by speed.
- Pads: release as note off or velocity 0; channel pressure on ch 10; notes 36-51 per printed pad.
- Buttons: that none sends a message, also Full Level and Note Repeat.
- Incoming notes or CCs: whether they light pads or set knob values (send note 36 ch 10, CC 3 ch 1).
- Profile warning: CC 10 and 11 missing between 9 and 12 is the factory assignment (`doc`).
