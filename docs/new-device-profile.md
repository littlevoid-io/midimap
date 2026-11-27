# New device: profile and driver

Rules to turn the probe results into a profile and a driver setup. Formats: [formats.md](formats.md). Method: [new-device.md](new-device.md).

## What a profile can hold

- Sources: CC (`ch<channel>ctrl<number>`) and notes (`ch<channel>n<number>`); channel 1-16, number 0-127.
- Values are 7 bit; a note off, or a note on with velocity 0, reads as 0.
- A `button` reads on (value above 0) or off; a pad's velocity is dropped.
- Not a source: pitch bend, aftertouch, channel pressure, program change, 14-bit CC pairs, NRPN, SysEx.
- Such controls, and keys of a keyboard, go to "Not in the profile" in the notes.
- One source per control: a second message of the same control (a Shift or bank variant) goes to the notes.

## Kinds

| Control | `kind` |
|---|---|
| Endless encoder or knob, absolute or relative | `encoder` |
| Knob with end stops, slider, strip that stays where left | `fader`: the host cannot set it, so it waits for pickup |
| Button, pad, footswitch, push of an encoder | `button` |
| Screen | `display` (shows the page number on the panel) |
| Printed control that sends nothing to the host (octave, hold, logo) | `fixed` |
| Empty place a joined control reaches into | `space` |

## Device patterns

| Pattern | Rule |
|---|---|
| Controls on several channels | Never assume one channel; record each group's channel |
| One relative encoder among absolute controls | Its own `encoding` ([formats](formats.md#profile)); the driver table's `encoder` for the rest |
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

## Names and order

- Encoders and knobs `k<n>`, faders and sliders `s<n>`, buttons `b<n>`, pads `p<n>`.
- Numbers printed on the device or in the manual name the control: `p1` is the pad numbered 1.
- The grid cell gives the position, also where printed numbers run bottom-up.
- Without printed numbers: reading order, rows top to bottom, each left to right, continuing across rows.
- Controls with a printed function: the legend, lowercase, no spaces (`pageup`, `shift`).
- Unlabeled controls: the manual's name, lowercase, no spaces (`main`, `left1`); else the kind's `<letter><n>`.
- The push of an encoder: its own `button` line, the encoder's name plus `press` (`k1press`, `mainpress`).
- The push takes the cell below its encoder, or right of it when that is taken.
- Encoder and push share a `join` named after the encoder (`k[1-4]` on both lines).
- A uniform row is one line with ranges: `k[1-8]` with `ch1ctrl[13-20]` ([formats](formats.md#profile)).
- Line order is the order auto-map (Follow) fills controls of a kind: by the names' numbers.

## Index

- `index` is the feedback address and the auto-map slot: Follow fills only controls with one.
- With a driver table, feedback goes to the source's type and channel, number `index`.
- Give `index` (usually the source number) to every control Follow should fill, also without LEDs.
- `-` for controls kept for actions (Shift) and for those Follow must skip.

## Layout

- Grid from the manual's panel figure: `row`, `col` from 1,1 at the top left; the grid cells are `assumed`.
- One column per channel strip; the left or right block gets its own columns.
- A tall fader: `height` over the rows beside it; a wide control: `width`.
- `join`: controls that form one body or one row; `legend`: the printed text.
- `icon`: only a name the panel icons define; `size`: px of a small square button.

## Defaults

- `default` only for controls with a printed purpose: page arrows `page.previous`, `page.next`.
- Shift: `layer.shift`; with Shift, page arrows `page.first`, `page.last` ([layers](layers.md#defaults)).
- Targets: the actions of [actions.md](actions.md); everything else stays empty.

## Driver

| Device has | Setup |
|---|---|
| Notes and CCs only, no feedback | Driver table with `name` and the port settings |
| Relative encoders, one encoding for all | `encoder` `offset`, `twos` or `signed` |
| LEDs or rings that take a value on the control's own message | `feedback` `value` |
| A host mode entered by fixed messages | `start`, `stop` (repeat, in order): disconnect, then connect |
| An answer or echo to the start | `ready`: its first bytes |
| Colours, display text, feedback on another channel, identity | Python driver |

- Ports: `port`, `role`, `exclude` ([formats](formats.md#driver-table)); how names match: [device](device.md#port-detection).
- Numbered mirror or DIN ports (`MIDIIN3`, `MIDIOUT3`): `exclude`. Names no setting can match go in the notes.
- `feedback value` sends the level 0-127: on a palette device that picks palette entries; note it.
- Without `ready` the device counts as ready at once.
- Python driver: only after the lead agrees; members in [device.md](device.md#drivers), model the reference driver.
- A device folder joins the `Driver` menu by itself; no registration, no test edits.

## Checks

- `uv run python -m tools.profilecheck <profile> [--driver <driver table>] [--log <probe log>]`.
- Prints every control with its message in hex (`CC 13 ch 16 (BF 0D)`), index, cell, span and `encoding`.
- Errors: parse errors, a grid cell taken twice, a shared feedback address with `feedback value`.
- Warnings: 1-2 numbers missing in a run, unknown icons, controls without `index`, a shared address.
- With `--log`: received sources missing from the profile, profile sources the log never saw.
- `uv run pytest` checks every device folder, with its driver table and probe log.
