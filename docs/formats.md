# Formats

Tab-separated tables with a header line. `-` or a missing trailing cell = default.

## Profile

`profiles/<device>.tsv`: one line per control, in the order auto-map fills them.

```
control	kind	row	col	source	index	width	height	join	legend	icon	size	default
k[1-8]	encoder	1	[3-10]	ch16ctrl[13-20]	[13-20]
pageup	button	2	1	ch1ctrl106	106	-	-	page	Page	chevron-up	-	page.previous 2=page.first
display	display	1	1	-	-	2	1
```

| Column | Content |
|---|---|
| `kind` | `encoder`, `fader`, `button`; panel only: `display`, `fixed`, `space` |
| `row`, `col` | Grid position on the panel |
| `source` | MIDI In channel name (`ch16ctrl13`, `ch10n37`); `-` for panel-only kinds |
| `index` | Address of the LED and display; `-` = no feedback |
| `width`, `height` | Grid tracks the control spans (default 1) |
| `join` | Controls with the same name draw as one shape |
| `legend` | Printed label; shown unbound, and on an icon button bound to an action |
| `icon` | Printed symbol: a name in `web/src/icons.ts`; another name draws nothing |
| `size` | Width in px where narrower than its tracks (XL3 Novation button: 40) |
| `default` | Default bindings: `<target>` on layer 1, `<n>=<target>` on layer `n`, `shift=<target>` a Shift binding; `-` for a fixed kind |

- `display`: the page number. `fixed`: a printed control that sends nothing (`Mode`).
- `space`: an empty place; with a `size`, the control joined before it reaches it.
- A `size` control sits at the end of its tracks.
- `default`: entries separated by spaces, one per layer at most (`page.previous shift=page.first`).
- `default`: a new map gets one every-page row per entry; `Restore default` binds those of the layer shown.
- XL3 defaults: [layers.md](layers.md#defaults).
- The columns after `index` are optional.
- `[a-b]` expands the line; every range of a line has the same length.
- XL3 protocol notes: [profiles/lcxl3.md](../src/midimap/profiles/lcxl3.md).

## Map

One row binds a control to a target.

```
control	target	page	mode	min	max	curve	label	color	group	pin	layer
k1	noise1:Amp
k2	geo1:Size	2	-	0.1	0.6	Quadratic.In	Size	ff8000
pagedown	page.next	-	-	-	-	-	-	-	-	1
pagedown	page.last	-	-	-	-	-	-	-	-	-	shift
```

| Column | Default | Content |
|---|---|---|
| `target` | | `<owner>:<parameter>`, `page.<next, previous, first, last>`, `preset.<next, previous, new, save, reset, name>`, `layer.<next, previous, shift, n>` |
| `page` | every page | Page from 1; replaces the every-page rows of its control there, except pinned |
| `mode` | by parameter | `range`, `toggle` (press flips `min` / `max`), `pulse` (`max` while pressed) |
| `min`, `max` | parameter range | Output range; `min` above `max` inverts |
| `curve` | `Linear.None` | `core/easing` name `<Family>.<In, Out, InOut, OutIn>` |
| `label` | parameter label; action name | Display name (`Next page`, `Save preset`) |
| `color` | white; auto rows blue | `rrggbb` |
| `group` | none | Name of the group of the row |
| `pin` | not pinned | `1`: on every page, no `page`; every layout skips its control |
| `layer` | 1 (base) | Layer of the row, from 1; `shift`: a Shift binding ([layers.md](layers.md)) |

- No action adds or removes a page: the panel does. `page.add`, `page.remove`: parse errors.
- An action binds on a button only; a press runs it.
- An action row on an encoder or fader binds nothing; `Unbound` lists its target.
- Several rows of one control drive several targets; the first one is shown.
- Rows of the map win over auto rows on their pages, by control and by target.
- A file may lack the columns after `target`: the next edit writes them.
- A `pin` with a `page` is a parse error.
- `preset.<name>`: recalls that preset; default label `<name>`. `preset.next`, `preset.previous`: by name.
- `preset.new`: a new preset from midimap. `preset.save`, `preset.reset`: of the current preset.
- `preset.<next, previous, new, save, reset>` are actions: a preset with such a name cannot be bound.
- `layer.<n>`: holds layer `n` (from 1) while pressed; default label `Hold layer <n>`.
- `layer.shift`: Shift Layer, holds the layer above the current one while pressed.
- `layer.previous`, `layer.next`: step the current layer (`Previous layer`, `Next layer`).
- An action from a button's menu: one row without `page` on the layer shown, or `shift`; no new column.
- A flagged pulse of a source (`<owner>:<name>`, [mapping](mapping.md#actions)) on an encoder or fader binds nothing.

## Values

`<name>.values.tsv` in `Presetfolder`: the values of a preset, beside its map `<name>.map.tsv`.

```
target	value
noise1:Amp	0.25
noise1:Mode	2
```

- `value`: par units; a menu as its index, a toggle 0 or 1.
- Written: whole numbers without a point, else the shortest text that reads back the same.
- A text read from the file is written back unchanged while it reads as the current value.
- Parse errors: another header, a line without a target or a finite number, a target named twice.
- A file with errors is left out of the current preset; the status line names the error.

## Driver table

A table on input 1 (`in_driver`) sets up the generic driver for any device.

```
setting	value
name	Desk Controller
start	F0 7E 7F 06 01 F7
ready	F0 7E
encoder	twos
feedback	value
```

| Setting | Default | Content |
|---|---|---|
| `name` | `MIDI controller` | Device name in the header of the panel |
| `start`, `stop` | none | Hex messages to start and release the device; repeat, in order |
| `ready` | ready at start | First bytes of the answer that makes the device ready |
| `encoder` | `absolute` | `absolute`, or ticks: `offset` (64 + ticks), `twos` (127 = -1), `signed` (65 = -1) |
| `feedback` | `none` | `value`: each control with an `index` gets its position (0-127) |

- SysEx runs from `F0` to `F7`; `start` and `stop` are the only settings that repeat.
- `feedback` `value` sends on the source message type, number `index`.
- Profile sources: channel 1-16, number 0-127.
- Errors show in `Status`, like map errors.
