# Formats

Tab-separated tables with a header line: profile, map, values, driver table. `-` or a missing trailing cell = default.

## Profile

`devices/<id>/profile.tsv`: one line per control, in the order auto-map fills them.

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
| `source` | MIDI In channel name (`ch16ctrl13`, `ch10n37`, pitch bend `ch1pitch`); `-` for panel-only kinds |
| `index` | Address of the LED and display; `-` = no feedback |
| `width`, `height` | Grid tracks the control spans (default 1) |
| `join` | Controls with the same name draw as one shape; a run of them is equally wide (below) |
| `legend` | Printed label; shown unbound, and on an icon button bound to an action |
| `icon` | Printed symbol: a name in `web/src/icons.ts`; another name draws nothing |
| `size` | Width in px where narrower than its tracks (XL3 Novation button: 40) |
| `default` | Default bindings: `<target>` on layer 1, `<n>=<target>` on layer `n`, `shift=<target>` a Shift binding; `-` for a fixed kind |
| `encoding` | An encoder's own encoding (choices of `encoder`, [driver table](#driver-table)); `-` = the driver's |

- `display`: the page number. `fixed`: a printed control that sends nothing (`Mode`).
- `space`: an empty place; with a `size`, the control joined before it reaches it.
- A `size` control sits at the end of its tracks.
- Run: controls of one `join` side by side on one row and height, none with a `size`.
- A run's controls are equally wide over its columns; their `width` only sets those columns.
- `default`: entries separated by spaces, one per layer at most (`page.previous shift=page.first`); [defaults](layers.md#defaults).
- XL3 profile notes: [devices/lcxl3/notes.md](../src/midimap/devices/lcxl3/notes.md).
- The columns after `index` are optional.
- `encoding` on another kind than `encoder` is a parse error.
- `encoding` is read by every driver; a driver module may decode other messages first (`input`).
- MiniLab 3: main encoder `offset`, knobs absolute ([notes](../src/midimap/devices/minilab3/notes.md)).
- A pitch bend source reads its 14 bits as 0..1; for a `fader` (a pitch strip or wheel).
- `[a-b]` expands the line; every range of a line has the same length.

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
| `target` | | `<owner>:<parameter>`, or an action: `page.*`, `preset.*`, `layer.*` ([actions](actions.md)) |
| `page` | every page | Page from 1; replaces the every-page rows of its control there, except pinned |
| `mode` | by parameter | `range`, `toggle` (press flips `min` / `max`), `pulse` (`max` while pressed) |
| `min`, `max` | parameter range | Output range; `min` above `max` inverts |
| `curve` | `Linear.None` | `core/easing` name `<Family>.<In, Out, InOut, OutIn>` |
| `label` | parameter label; action name | Display name (`Next page`, `Save preset`) |
| `color` | white; auto rows blue | `rrggbb` |
| `group` | none | Name of the group of the row |
| `pin` | not pinned | `1`: on every page, no `page`; every layout skips its control |
| `layer` | 1 (base) | Layer of the row, from 1; `shift`: a Shift binding ([layers.md](layers.md)) |

- Several rows of one control drive several targets; the first one is shown.
- Rows of the map win over auto rows on their pages, by control and by target.
- A file may lack the columns after `target`: the next edit writes them.
- A `pin` with a `page` is a parse error.

## Values

`<name>.values.tsv` in `Presetfolder`: the values of a preset, beside its map `<name>.map.tsv`.

```
target	value
noise1:Amp	0.25
noise1:Mode	2
```

- `value`: par units; a menu as its index, a toggle 0 or 1.
- Written: whole numbers without a point, else the shortest text that reads back; a read text is kept while it still matches.
- Parse errors: another header, no target or finite number, a target twice.
- A file with errors is left out of the current preset; the status line names the error.

## Driver table

`devices/<id>/driver.tsv`, or a table on input 1 (`in_driver`): the device name, its ports, the generic driver setup.

```
setting	value
name	Desk Controller
port	DESK
role	MIDIIN2 MIDIOUT2
exclude	MIDIOUT3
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
| `encoder` | `absolute` | Encoders without an `encoding`: `absolute`, or ticks: `offset` (64 + ticks), `twos` (127 = -1), `signed` (65 = -1) |
| `feedback` | `none` | `value`: each control with an `index` gets its position (0-127) |
| `port` | not found by name | Device text in its port names, a whole word, before a unit number if any (`DESK 1`, `Minilab3`) |
| `role`, `exclude` | none | In and out text of a preferred port, in order; text of ports never tried; repeat |

- SysEx runs from `F0` to `F7`.
- A device with a driver module (`driver.py`) reads every setting; the module adds to them ([driver](new-device-driver.md)).
- `role` and `exclude` need a `port`. XL3 table: [driver.tsv](../src/midimap/devices/lcxl3/driver.tsv).
- Port detection: [device](device.md#port-detection).
- `feedback` `value` sends on the source message type, number `index`; nothing to a pitch bend source.
- Profile sources: channel 1-16, number 0-127; `pitch` without a number. Errors show in `Status`, like map errors.
