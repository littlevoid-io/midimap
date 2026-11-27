# New device: profile and driver

Rules to turn the probe results into a profile and a driver setup. Formats: [formats.md](formats.md). Method: [new-device.md](new-device.md).

## What a profile can hold

- Sources: CC (`ch<channel>ctrl<number>`) and notes (`ch<channel>n<number>`); channel 1-16, number 0-127.
- Values are 7 bit; a note off, or a note on with velocity 0, reads as 0.
- A `button` reads on (value above 0) or off; a pad's velocity is dropped.
- Not a source: pitch bend, aftertouch, channel pressure, program change, 14-bit CC pairs, NRPN, SysEx.
- Such controls go to "Not in the profile" in the notes, with their messages.
- A device whose editor can switch such a control to CC: note it; the profile keeps the factory setting.
- One source per control; a control sending two messages: the main one in the profile, the other in the notes.

## Kinds

| Control | `kind` |
|---|---|
| Endless encoder | `encoder` |
| Knob with end stops, slider | `fader`: the host cannot set it, so it waits for pickup |
| Button, key, pad, footswitch | `button` |
| Screen | `display` (shows the page number on the panel) |
| Printed part that sends nothing (a mode LED, a logo button) | `fixed` |
| Empty place a joined control reaches into | `space` |

- An encoder whose position the host sets: `encoder`, with feedback to its own number.
- Keys of a keyboard: not in the profile; their note range goes in the notes.

## Names and order

- Encoders and knobs `k<n>`, faders and sliders `s<n>`, buttons `b<n>`, pads `p<n>`.
- Numbers in reading order: rows top to bottom, each left to right; they continue across rows.
- Buttons with a printed function: the legend, lowercase, no spaces (`pageup`, `shift`).
- A uniform row is one line with ranges: `k[1-8]` with `ch1ctrl[13-20]` ([formats](formats.md#profile)).
- Line order is the order auto-map (Follow) fills controls of a kind: reading order.

## Index

- `index` is the feedback address and the auto-map slot: Follow fills only controls with one.
- With a driver table, feedback goes to the source's type and channel, number `index`.
- Give `index` (usually the source number) to every control Follow should fill, also without LEDs.
- `-` for controls kept for actions (Shift) and for those Follow must skip.
- The check warns on a shared feedback address; with `feedback value` it is an error.

## Layout

- Grid from the product photo: `row`, `col` from 1,1 at the top left.
- One column per channel strip; the left or right block gets its own columns.
- A tall fader: `height` over the rows beside it; a wide button: `width`.
- `join`: controls that form one body or one row of buttons.
- `legend`: the printed text; `icon`: only a name the panel icons define; `size`: px of a small square button.
- Positions read from a photo are `assumed` until the human confirms them.

## Defaults

- `default` only for controls with a printed purpose: page arrows `page.previous`, `page.next`.
- Shift: `layer.shift`; with Shift, page arrows `page.first`, `page.last` ([layers](layers.md#defaults)).
- Targets: the actions of [actions.md](actions.md); everything else stays empty.

## Driver

| Device has | Setup |
|---|---|
| Notes and CCs only, no feedback | Profile; driver table with `name` only |
| Relative encoders, one encoding for all | Driver table `encoder` `offset`, `twos` or `signed` |
| LEDs or rings that take a value on the control's own message | Driver table `feedback` `value` |
| A host mode entered by fixed messages | Driver table `start`, `stop` (repeat, in order) |
| An answer or echo to the start | Driver table `ready`: its first bytes |
| Palette or RGB colours, display text, feedback on another channel | Python driver |
| Mixed encodings, ports found by name, identity, mode reports | Python driver |

- Encoding names: `offset` 64 + ticks, `twos` 127 = -1, `signed` 65 = -1 ([formats](formats.md#driver-table)).
- `feedback value` sends the level 0-127: on a palette device that picks palette entries; note it.
- The generic driver sends no identity request and finds no ports: the notes give `Inport`, `Outport` names.
- Without `ready` the device counts as ready at once.

## Python driver

- Only when the driver table cannot express a needed feature, and after the lead agrees.
- Members: [device.md](device.md#drivers); model: the reference driver ([locations](new-device.md#locations)).
- Imports: standard library and `midimap.core`, `midimap.drivers` only.
- Tests in their own file, modelled on the reference driver's tests.
- Not added to the driver menu: that changes the `Driver` par of the tox; the lead does it.

## Checks

- `uv run python -m tools.profilecheck <profile> [--driver <driver table>] [--log <probe log>]`.
- Prints every control with its message in hex (`CC 13 ch 16 (BF 0D)`), index, cell and span.
- Errors: parse errors, a grid cell taken twice, a shared address with `feedback value`.
- Warnings: 1-2 numbers missing in a run, unknown icons, controls without `index`.
- With `--log`: logged sources missing from the profile, profile sources the log never saw.
- `uv run pytest` runs the check on every profile, with its driver table where one exists.
