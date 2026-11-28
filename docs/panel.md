# Panel

The panel page: display, page maps, selection, lights, the preset cell and access from other machines. Edit tools: [panel-edit.md](panel-edit.md). Gestures: [perform.md](perform.md). TouchDesigner side: [panel-host.md](panel-host.md).

The panel in `edit`, page 1 of the fixture host (`npm run screenshots`):

![The panel in edit mode](screenshots/edit.png)

## Display

- The panel draws the profile's controls with label, value, position and color of the current page.
- Laid out like the device: `width`, `height`, `join`, `size` of the profile.
- A run of joined controls ([formats](formats.md#profile)) is one body on the tracks, split into equal widths.
- A control over several rows or columns raises the smallest of them first: they come out equal.
- Header: device name, status, page maps, layer toggles ([layers](layers.md#panel)), mode toggle.
- The status dot is green while the status is `ready`; the preset note follows the status.
- `exposed` of `state`: a yellow warning after the note, the panel is open to the network without a key.
- A host of another protocol version: the page shows only the mismatch ([protocol](protocol.md#version)).
- Footer, left: the selection (control, binding, group). Right: warning, note or help line, then `?`.
- `?` shows control names, the status and the footer help line.
- Header and footer icons are `IconButton`s: `label` is the tooltip and `aria-label`.
- A changed value: an accent dot at the top right of its cell (`changed`).
- A recall warning (`missing`, `driven`) replaces the value line, in the alert tone.

## Page maps

- The header shows every page as a small map: a mark per control in its binding color.
- Page maps leave out `display`, `fixed` and `space`, and ignore `size`; a run's marks are equally wide.
- A click on a page map shows that page.
- The draft page (empty, after the last one): dashed frame, dimmed `Draft` overlay.
- After the last page map: an empty page map with `+`; it shows the draft. Hidden while the draft shows.
- Reorder (`edit`, two or more pages): drag a page map sideways; it moves on release.
- A press moves nothing until the pointer is 6 px away (`THRESHOLD`); a release before is a click.
- Landing: a white bar in the gap; the draft does not move and nothing lands after it.
- The page map captures the pointer: mouse, touch and pen alike. No keyboard reorder.
- Remove: `-` at the top right of a page map, on hover or focus; none while one page is left.
- Touch (no hover): `-` shows on the page shown only. It acts at once; undo restores.
- Leaving the draft without a binding removes it; pins alone do not keep it.
- Page rules: [pages.md](pages.md).

## Selection

- Click a control: selected; the footer shows label, value and target.
- A press on empty space clears the selection (page, header, footer, grid gaps, margins).
- Rectangle from empty space or an unbound control: selects the bound controls it touches.
- No rectangle from buttons, fields, the tab bar or a bound cell (its press drags).
- Rectangle with Ctrl adds, with Shift removes; cells preview the result while dragged (`lassoed`).
- Ctrl click toggles a control; Shift click selects rows and columns from the last click.
- `Selected` of `panel` holds the names, separated by spaces.
- Unbound controls do not count in a selection that holds a binding.
- Selected bindings that are a whole group on the page shown act as that group.
- Code: `src/state/lasso.ts`, `src/select.ts`.

## Lights

Soft takeover: `k2`, `s1` wait for pickup at their device positions, `s2` is picked up:

![Pickup](screenshots/pickup.png)

| Type | Light |
|---|---|
| float | Arc or bar; from the middle when the range crosses 0 |
| int | Segments; a float beyond the kind's limit (encoder 12, fader 24, button 5) |
| menu | One lit segment; with more items than segments a window that keeps two muted segments beyond the item; a move pulses them |
| toggle | Solid or dim |
| pulse, momentary, action | Hollow |

- A toggle, pulse or momentary on an encoder or fader is full when on.
- A bound encoder or fader has a mark at its origin and a track tinted in its color.
- A value change makes the light glow (1.8 s tail).
- A button with a profile `icon` draws its light as that icon, below the legend.
- With `Panelhardwarepositions`, each bound fader shows its device position as a white line.
- A fader waiting for takeover has the travel left outlined. An encoder the host sets (XL3) has none.
- An unbound encoder or fader that moves shows its position in a neutral tone.
- An unbound button pressed at the device lights while held; a page press of it lights nothing.
- Encoder ring: 26 px right of the value line; above it, and larger, from a 38 x 78 px cell.
- Cell sizes follow the profile, not the viewport: a container query on `EncoderFace`.

## Preset cell

- The `display` cell: preset name on the label line, `Page 1 / 3` on the value line.
- `Live`: `sensors` icon and quieter ink. An accent dot while the preset differs.
- A click on the name renames it in place (Enter or blur renames, Escape keeps); not for `Live`.
- Save and Reset on the label line, dimmed while `Live` is current.
- `expand_more`: the list, `Live`, a divider, then the presets; a pick recalls and closes.
- List rows: duplicate and delete on hover or focus; delete acts at once, undo restores.
- The `Live` row duplicates into a new preset, then the name field opens.

## Other machines

- `Panelnetworkaccess` on: the server listens on every address; off (default): 127.0.0.1 only.
- `Panelurl`: `http://<address>:<Panelport>/?key=<Panelkey>`; no query while `Panelkeyrequired` is off.
- `Panelnetworkaccess` on, `Panelkeyrequired` off: access stays allowed, with a warning on both sides.
- COMP: read-only `Panelwarning` (expression) under `Panelnetworkaccess`; empty otherwise or with `Panelactive` off.
- Page: `exposed` of `state`; a change of either toggle sends `state` (`core/fields.py`).
- With several network adapters `Panelurl` takes the last address.
- `Panelshowqrcode` opens a QR code window (`window_qr`) of `Panelurl`, with a link and `Copy`.
- The QR code is drawn on this machine (OpenCV of TouchDesigner).
- `Panelactive` or `Panelnetworkaccess` off closes `window_qr`.
- No TLS: key and edits cross the network in plain text; trusted networks only.
