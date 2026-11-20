# surface

Maps the controls of a MIDI controller to parameters, with ranges, curves, pages, colors and display text. Plan, terms and decisions: [PLAN.md](PLAN.md).

State: the TD-free core (phase 1). No COMP yet.

## Profile

`profiles/<device>.tsv`: one line per control, in the order auto-map fills them.

```
control	kind	row	col	source	index
k[1-8]	encoder	1	[3-10]	ch16ctrl[13-20]	[13-20]
shift	button	2	1	ch7ctrl63	-
```

- `kind`: `encoder`, `fader`, `button`.
- `row`, `col`: grid position for the screen map.
- `source`: MIDI In channel name (`ch16ctrl13`, `ch10n37`).
- `index`: address of the control's LED and display; `-` = no feedback.
- `[a-b]` expands the line; every range of a line has the same length.

## Map

One row binds a control to a target. `-` or a missing trailing cell = default.

```
control	target	page	mode	min	max	curve	label	color
k1	noise1:Amp
k2	geo1:Size	2	-	0.1	0.6	Quadratic.In	Size	ff8000
pagedown	page.next
```

| Column | Default | Content |
|---|---|---|
| `target` | | Parameter `<owner>:<parameter>`, or an action: `page.next`, `page.previous` |
| `page` | every page | Page number from 1 |
| `mode` | by parameter | `range`, `toggle` (press flips `min` / `max`), `pulse` (`max` while pressed) |
| `min`, `max` | parameter range | Output range; `min` above `max` inverts |
| `curve` | `Linear.None` | Easing of `utils/easing` (`Quadratic.In`) |
| `label` | parameter label | Display name |
| `color` | white, auto rows blue | `rrggbb` |

- Several rows of one control drive several targets; the first one is shown.
- Manual rows (the map file) win over auto rows on their pages, by control and by target.

## Behavior

- The parameter owns the value. The session reads it and keeps control positions only.
- Encoder, absolute: position -> curve -> `min`..`max`. After an edit elsewhere or a page change, `syncs` returns the positions to send to the device.
- Encoder, relative: ticks x 1/127 from the parameter's position.
- Fader: ignored until it is within 0.03 of the parameter's position or crosses it (soft takeover).
- Int, menu, toggle and pulse parameters take whole values (rounded half up); the position inside a step is kept.
- Curves that overshoot (Back, Elastic, Bounce) have no unique position per value.
- Auto-map: switches on buttons, everything else on encoders, then faders; only controls with feedback, in profile order; overflow goes to the next page.
- Buttons are dimmed to 15 % while their value is at `min`.

## Code

| File | Content |
|---|---|
| `surface_tables.py` | Shared tsv rules |
| `surface_profile.py` | `parseProfile`, `Control`, `sourceName` |
| `surface_rows.py` | `parseMap`, `toCells`, `Row` |
| `surface_params.py` | `Param` (what a host reports per parameter), `Binding`, `resolve` |
| `surface_values.py` | `toValue`, `toPosition`, `held`, `valueText` |
| `surface_pages.py` | `bindings` (rows of a page, manual over auto), `pageCount`, `missing` |
| `surface_automap.py` | `autoRows` |
| `surface_session.py` | `Session`: `bind`, `input` -> `Write` / `Action`, `states`, `syncs` |
| `surface_generic.py` | Driver for any profile: `decode`; no feedback |
| `surface_lcxl3.py` | Launch Control XL 3 driver: `start`, `stop`, `decode`, `feedback`, `position`, `title`. Notes: [profiles/lcxl3.md](profiles/lcxl3.md) |
| `spec/vectors.json` | Cases shared with the web port: values, texts, XL3 bytes, auto-map |

- A driver is a module with `start`, `stop`, `decode`, `feedback` and `position`. Messages are tuples of bytes.
- Tests: `tests/test_surface_*.py`.
