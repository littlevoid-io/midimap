# Akai Professional MPD218

Protocol notes of the Akai Professional MPD218 for its profile `profile.tsv` and driver table `driver.tsv`. Profiled: program 1 (`chroma10`), control bank A, pad bank A.

Sources (read 2026-11-27, again 2026-11-28):

- User guide, Manual Version 1.0: [cdn.inmusicbrands.com](https://cdn.inmusicbrands.com/akai/attachments/MPD218/MPD218-UserGuide-v1.0.pdf), read from a copy at [library.yorku.ca](https://library.yorku.ca/ds/wp-content/uploads/2024/09/MPD218-UserGuide-v1.0.pdf).
- Factory presets, 9 `.mpd218` files dated 2022-04-29: [MPD218-FactoryPresets.zip](https://cdn.inmusicbrands.com/akai/MPD218-FactoryPresets.zip). Values read with the community layout below: `community`.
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

- One USB MIDI port each way; no DIN ports (`doc`, Technical Specifications: "1 USB port").
- `port` `MPD218`: the Windows name has no unit number (unit 0).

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
- Programs 1-9 share the knob setup below; pads differ (scales, MPC layout, program changes in 7 and 9) (`community`).
- While Prog Select or NR Config is held, pads send nothing (`doc`).
- Preset dump request `F0 47 00 34 12 00 01 <preset> F7` (`community`): undocumented, not for the driver.

## Controls

Program 1 (`chroma10`), bank A unless named:

| Controls | Message | Values | Mark |
|---|---|---|---|
| Knobs 1-6, bank A | CC 3, 9, 12, 13, 14, 15, ch 1 | 0-127, held by the device | `community` |
| Knobs 1-6, bank B / C | CC 16-21 / CC 22-27, ch 1 | 0-127 | `community` |
| Pads 1-16, bank A | Notes 36-51, ch 10, printed pad order | Velocity; channel pressure | `community` |
| Pads 1-16, bank B / C | Notes 52-67 / 68-83, ch 10 | Velocity; channel pressure | `community` |
| Ctrl Bank, Pad Bank, Prog Select, NR Config, Full Level, Note Repeat | None | Device functions | `assumed` |

- Pad trigger: momentary in all factory programs (`community`); release message (note off or velocity 0): `assumed`.
- Full Level: pads send velocity 127. Note Repeat: held pads retrigger at Time Division (`doc`).
- Channel byte of the preset file is 1-based: Bitwig preset ch 2, 3 reads as `B1`, `B2` in its script (`script`).
- Knob value 0-127 is kept per knob across program changes (`community`).

## Layout

From the Features figure, user guide page 4 (`doc`; grid cells `assumed`):

| Row | Columns 1-6 | Columns 7-10 |
|---|---|---|
| 1 | Knob 1 (1-3), Knob 2 (4-6) | Pads 13-16 (`p13`-`p16`), join `pads` |
| 2 | Knob 3, Knob 4 | Pads 9-12 |
| 3 | Knob 5, Knob 6 | Pads 5-8 |
| 4 | Ctrl Bank (1-2), Prog (3-4), Pad Bank (5-6) | Pads 1-4, rows 4-5 |
| 5 | Full Level, NR Config, Note Repeat | |

- Figure: knob area about 26% of the width, pads about 62%; the panel gets about 40% to 60%.
- Knobs 3 columns, buttons 2: both rows of three buttons sit under the two knobs, as printed.
- Pads named by printed number, bottom-up: `p1` is Pad 1, bottom left; the legend repeats it.
- Pads 1-4 span both button rows, as on the device; the panel draws them taller than the other pads.
- Reason: track heights follow the natural size of their controls (button rows 40 px, knob rows 56 px).
- Legends as printed: `Prog` (the manual's "Prog Select"); bank LEDs A, B, C are not drawn.
- Secondary pad legends (1/4 ... Tap Tempo) are NR Config functions.

## Encoders

- Knobs: "360° potentiometers" (`doc`): endless, profiled as absolute `encoder`. Detents unknown.
- Factory programs: type CC, range 0-127 (`community`): absolute; the driver table keeps `encoder` `absolute`.
- Editor types: CC, Aftertouch, Inc/Dec 1 (NRPN data increment/decrement), Inc/Dec 2 (CC, `01` right, `7F` left) (`community`).
- Inc/Dec 2 is `twos`; the vendor Bitwig preset uses it on ch 2 and 3 (`script`).
- Host-set knob value: no message documented; a knob jumps from its own value on the next turn.

## Feedback

| Feedback | Message | Result | Mark |
|---|---|---|---|
| Pad backlight (red) | None documented | Device's own | `doc` |
| Bank LEDs A-C, Full Level LED | None documented | Device's own | `doc` |

- The vendor Bitwig script sends nothing to the MPD218; its pad SysEx (`F0 47 00 <35|36> 31 ...`) is for MPD226/MPD232 (`script`).
- No document gives a host message for any LED; a SysEx setting would be a memory write, never used.
- Driver table: `feedback` `none`. The profile `index` only sets auto-map slots.

## Not in the profile

- Knob banks B and C (CC 16-27), pad banks B and C (notes 52-83): bank variants of `k1`-`k6`, `p1`-`p16`.
- Pad channel pressure (`D9 <pressure>`); poly aftertouch in programs 5 and 8: not sources.
- Program changes of pads in programs 7 and 9: not sources.
- The six buttons: device functions, `fixed`.

## Vendor document differs

- None found. Not probed.

## Not tested

- Port names on macOS and Linux; identity answer bytes and delay (`F0 7E 7F 06 01 F7`).
- Program in use at power-on; whether a program change sends a message.
- Knobs: detents, end at 0 and 127, steps per message by speed.
- Pads: channel pressure on ch 10; pad LEDs on incoming notes.
- Profile warning: CC 10 and 11 missing between 9 and 12 is the factory assignment (`community`).

Settings the user keeps: program 1 selected (Prog Select + pad 1), Ctrl Bank A, Pad Bank A (LEDs at A).

Hardware checklist, most important first (TouchDesigner or the browser demo, `Driver` `auto`):

1. Plug in: status `ready`, device name MPD218 (Windows port `MPD218`, macOS `MPD218 Port A`).
2. Hold Prog Select, press pad 1; Ctrl Bank and Pad Bank LEDs at A.
3. Turn knob 1 to both ends: `k1` moves 0 to 1 on the panel; repeat for knob 6 (`k6`).
4. Bind pad 1 (bottom left) and pad 16 (top right) as toggles; tap each: its toggle flips once per tap.
5. Press Ctrl Bank once (LED B), turn knob 1: the panel does not move (CC 16); press twice more to A.
6. Bind `k1` in the panel, change the parameter in the host, then turn knob 1: it jumps from its own value.
7. Press Full Level, NR Config, Note Repeat, Ctrl Bank, Pad Bank alone: nothing moves on the panel.
8. Bind `p1` as a toggle and tap it: the pad light stays the device's own (no host LED).
