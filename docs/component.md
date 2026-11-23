# Component

Pars and TouchDesigner behavior of `surface.tox`. Network: [architecture.md](architecture.md#network).

## Pars

| Par | Purpose |
|---|---|
| `Active` | Off: the device is released (the XL3 leaves DAW mode) |
| `Driver` | Device protocol; a table on `in_driver` replaces it |
| `Inport`, `Outport` | MIDI port names; no MIDI Device Mapper entry needed. Empty `Outport`: no output |
| `Profile` | Profile table, synced with its file; a table on `in_profile` replaces it |
| `Mapfile` | Map table file; relative inside the project folder (forward slashes), else absolute |
| `Root` | COMP the target paths are relative to (default: the parent) |
| `Follow` | Auto-map the current operator of the network editor |
| `Automapped` | The auto-mapped operator (read-only) |
| `Builtin` | Auto-map and operator drops also map built-in pars (off: custom only) |
| `Closegaps` | Close Gaps on Par Change: lay out a group's pars again without gaps |
| `Pollalways` | Poll 4 times a second also without auto-map, for pars joining groups |
| `Page`, `Pages` | Current page and page count |
| `Relative` | Encoders send ticks instead of positions |
| `Ledminencoder`, `Ledminbutton` | LED level at position 0 / button off (0..1, default 0.15) |
| `Presetfolder` | Preset folder; relative as `Mapfile`. Empty: the project folder |
| `Preset` | Current preset, a menu of `Live` and the preset names; a pick recalls it. Empty: the live state |
| `Marks` | Change Marks (default on): off hides `changed` and `differs`; warnings stay |
| `Map`, `Mapport`, `Openmap` | Screen map on / off; port on 127.0.0.1; open it in a window |
| `Mode` | Screen map mode for every page: `edit` (default) changes the map, `perform` drives controls |
| `Editdrive` | Drive in Edit (default on): LED, track and arc drive in `edit` |
| `Showhardwarepositions` | Show Hardware Positions (default on): device position and pickup travel of encoders and faders |
| `Maprebuild` | Rebuild Map: `npm run build` in `web`, reload the Web Render TOP |
| `Mapremote`, `Mapurl`, `Mapqr` | Reach the map from other machines; its address with key; its QR code |
| `Reload` | Read the tables again and restart the device |
| `Status` | Device state, or a table error |
| `Missing` | Targets that bind nothing: not found, or an action on an encoder or fader |
| Page `Controls` | One par per control, bound to its target on the current page |

- `Closegaps` acts when a mode shows or hides pars, or a control is cleared or taken.
- `Closegaps` off: auto rows keep their controls.
- `Pollalways` off: the poll runs while `Follow` is on or an operator is auto-mapped.
- The poll also refreshes preset marks of targets on other pages ([presets.md](presets.md#changes-and-warnings)).
- Device `page.next` / `page.previous`: change the page; with `shift` held: the last or the first page.
- An encoder LED grows from `Ledminencoder` to the full binding color with its value.
- Button LEDs look dimmer at low levels. XL3 faders have no LED.
- `Mode`: the page sets it with `switch`; a change of `Mode` or `Preset` reaches the page through `parexec_surface` of `view`.
- `Editdrive`: reaches the page through `parexec_surface` once the tox lists it ([values.md](values.md#drive-in-edit)).
- `Showhardwarepositions`: for every page; reaches it through `parexec_surface` once the tox lists it.
- `Maprebuild` needs Node; the page header shows `Rebuilding`; a failed build is logged.
- `Mapremote` off (default): 127.0.0.1 only. `Mapurl` is read-only.
- `Status`: `off`, `waiting for the device`, `ready`, `device left host mode`, `reconnecting`, `device not connected`.
- `Controls`: a header per kind, a separator per row of the device.
- Page `Surface` has the sections `Device`, `Map`, `Presets`, `Auto-map` and `Screen Map`.

## Actions

Page `Actions`: one pulse per action; the preset actions start a section.

| Par | Label | Action |
|---|---|---|
| `Pagenext` | Next Page | `page.next` |
| `Pageprevious` | Previous Page | `page.previous` |
| `Presetnext` | Next Preset | `preset.next` |
| `Presetprevious` | Previous Preset | `preset.previous` |
| `Presetnew` | New Preset | `preset.new` |
| `Presetsave` | Save Preset | `preset.save` |
| `Presetreset` | Reset Preset | `preset.reset` |

- Names, labels, order: `ACTION_PARS` from `ACTIONS` (`core/rows.py`); `Build` adds the page.
- `Build` destroys no par: a par of a removed action stays until destroyed by hand.
- Removed 2026-11-23: `Pageadd`, `Pageremove`; pages are added and removed on the screen map.
- A pulse runs the action through `SurfaceExt.Apply`, as a device button: same undo steps.
- After a pulse `parexec_surface` sends the state to the screen map.
- A pulse from a script runs its action after that script, not inside it.
- A drop of one of these pars on a button binds its action ([mapping.md](mapping.md#drops)).

## Presets

- Model, actions and marks: [presets.md](presets.md).
- `Preset` menu: `menuSource` is `SurfaceExt.Presets.menu`: `_live` (label `Live`), then the names.
- Code writes `Preset` on recall, new, rename and delete; the live state writes it empty.
- A pick of the current preset is ignored; a pick of empty or `_live` recalls the live state.
- A `Presetfolder` change lists the folder again, clears the note and sends the state to the screen map.
- A `Marks` change flushes and sends the state (`parexec_surface` of `surface`).
- `execute_save` (`onProjectPreSave`) writes the current preset or the live state, then sends the state.
- Preset status notes show after `Status` on the screen map; `Status` itself is not written.

## Greyed out

| Par | While |
|---|---|
| `Driver` | A table on `in_driver` |
| `Profile` | A table on `in_profile` |
| `Relative`, `Ledminencoder`, `Ledminbutton` | Driver other than `lcxl3`, or a table on `in_driver` |
| `Mode`, `Showhardwarepositions`, `Openmap`, `Maprebuild`, `Mapremote` | `Map` off |
| `Editdrive` | `Map` off, or `Mode` `perform` |
| `Mapurl`, `Mapqr` | `Map` or `Mapremote` off |

## Inputs

- Input 0 (`in_profile`): a profile table in place of `Profile`.
- Input 1 (`in_driver`): a driver table in place of `Driver` ([formats.md](formats.md#driver-table)).
- An empty input counts as unwired.

## Targets

- Control pars bind to their targets; targets stay constant, editable pars.
- A change from device, target UI or script reaches `parexec_surface`, which sends feedback.
- Toggles read 0 / 1, menus their index on the control pars.
- Pulse targets are pulsed on press and not bound.
- Targets driven by an expression or an export are not written.
- Pars of the surface COMP are not bound; its `Actions` pars bind their actions instead.
- A renamed or moved owner, or a renamed par, keeps its rows; table and file are rewritten.
- A control par binds its owner by id, only while the owner is at the bound path.
- An owner rename is followed at once: `opexec_targets`, else the next `Flush` (`Mapping.moved`).
- A par rename is followed at the next bind: page change, table change, `Reload`.
- A removed target is listed in `Missing`; its row binds again when the target is back.
