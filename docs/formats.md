# Formats

Everything Midimap stores is a small tab-separated text file: what a controller looks like, how to talk to it, what is mapped and which values a preset holds. The panel writes the map and the presets for you; you open them to read a diff, to fix something in bulk or to describe a new controller. Each file starts with a header line, and `-` or a missing trailing cell means "default".

| File | Holds | Who writes it |
|---|---|---|
| `devices/<id>/profile.tsv` | The controls of a controller and their panel layout | You, once per device |
| `devices/<id>/driver.tsv` | Device name, port names, start messages | You, once per device |
| `Mapfile`, `<name>.map.tsv` | Bindings: control to target | The panel, on every edit |
| `<name>.values.tsv` | The values of a preset | The panel, on save |

- A file that fails to parse is not loaded; `Status` names the line and the reason.
- Shipped devices to copy from, each with a `notes.md`: [src/midimap/devices](../src/midimap/devices).

## Profile

One line per control, in the order Follow fills them. Example: [lcxl3/profile.tsv](../src/midimap/devices/lcxl3/profile.tsv); columns and rules: [profile.py](../src/midimap/core/profile.py).

```
control	kind	row	col	source	index	width	height	join	legend	icon	size	default
k[1-8]	encoder	1	[3-10]	ch16ctrl[13-20]	[13-20]
pageup	button	2	1	ch1ctrl106	106	-	-	page	Page	chevron-up	-	page.previous 2=page.first
```

- The first six columns say what the control is and where it sits; the rest only shape the drawing.
- `[a-b]` expands a line into several controls; every range of a line has the same length.
- `source` is the name TouchDesigner's MIDI In gives the message: `ch16ctrl13`, `ch10n37`, `ch1pitch`.
- `index` is where feedback goes; without one the control has no LED and Follow skips it.
- Kinds `display`, `fixed` and `space` are only drawn, so the panel looks like the device.
- `join`: controls sharing a name draw as one shape; `icon` takes a name from [icons.ts](../web/src/icons.ts).

## Driver table

How to find and start the device, for controllers that need no code. As a file, or a table on input 1 (`in_driver`). Settings and defaults: [settings.py](../src/midimap/drivers/settings.py).

```
setting	value
name	Desk Controller
port	DESK
role	MIDIIN2 MIDIOUT2
start	F0 7E 7F 06 01 F7
ready	F0 7E
encoder	twos
feedback	value
```

- `port`, `role` and `exclude` describe the port names ([port detection](device.md#port-detection)); without `port` you set the ports by hand.
- `encoder` says how the encoders count: positions, or one of three tick encodings; one encoder can differ (`encoding` in the profile).
- `feedback` `value` sends each control its position back, addressed by its `index`.
- A device with a `driver.py` still reads this table; the code adds to it.

## Map

One row binds one control to one target, optionally on one page and layer. Columns and rules: [rows.py](../src/midimap/core/rows.py).

```
control	target	page	mode	min	max	curve	label	color	group	pin	layer
k1	noise1:Amp
k2	geo1:Size	2	-	0.1	0.6	Quadratic.In	Size	ff8000
pagedown	page.last	-	-	-	-	-	-	-	-	-	shift
```

- A target is `<owner>:<parameter>` or an action name ([layers](layers.md#button-menu)).
- Only `control` and `target` are needed; an empty cell follows the parameter.
- A row without a `page` is on every page; a row with one replaces it there.
- `min` above `max` inverts; curve names: [curves.json](../spec/curves.json).

## Values

`<name>.values.tsv` sits beside its `<name>.map.tsv` in `Presetfolder`: two columns, `target` and `value`, in the parameter's own units (a menu as its index). A file with errors is left out of the preset ([presets](presets.md)).
