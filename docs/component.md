# Component

Pars and TouchDesigner behavior of `midimap.tox`. Network: [architecture.md](architecture.md#network).

## Pars

Page order: `Midimap`, `Panel`, `Map`, `Device`, `Actions`, `Controls`, `Dev`.

Page `Midimap`: primary setup only, in the sections `Device`, `Presets`, `Follow` and `Panel`:

| Par | Purpose |
|---|---|
| `Active` | Off: the device is released (the XL3 leaves DAW mode) |
| `Driver` | Device protocol; a table on `in_driver` replaces it |
| `Inport`, `Outport` | MIDI port names (StrMenu of the ports TouchDesigner sees; free text accepted); no MIDI Device Mapper entry needed. Both empty (default): found by name ([detection](device.md#port-detection)). One set: the other side has no port |
| `Reload` | Read the tables again and restart the device (under a separator) |
| `Status` | Device state, or a table error |
| `Inportused`, `Outportused` | In Port Used, Out Port Used (read-only): the ports open; empty while closed |
| `Presetfolder` | Preset folder; relative as `Mapfile`. Empty: the project folder |
| `Followselection` | Map the current operator of the network editor (the auto group) |
| `Followedoperator` | The followed operator (read-only) |
| `Panelactive` | Panel Active: panel on / off (header `Panelhead`) |
| `Panelopen`, `Panelshowqrcode` | Open Panel in its window where it was ([window](panel.md#window)); Show Panel QR Code of `Panelurl` |

Page `Panel` (no header: the page title names it), then the section `Access` (header `Accesshead`):

| Par | Purpose |
|---|---|
| `Panelmode` | Panel mode for every page: `edit` (default) changes the map, `perform` drives controls |
| `Paneldriveinedit` | Drive in Edit (default on): LED, track and arc drive in `edit` |
| `Panelhardwarepositions` | Hardware Positions (default on): device position and pickup travel of encoders and faders |
| `Panelport` | Port on 127.0.0.1 |
| `Panelwidth`, `Panelheight` | Width, Height (under a separator): size of the panel window, panel units (default 1100 x 600, least 200) |
| `Panelx`, `Panely` | X, Y: position of the panel window from the bottom left of the primary display (default 410, 240) |
| `Panelkeyrequired`, `Panelkey` | Key Required (default on); the key, saved with the project |
| `Panelnetworkaccess`, `Panelurl` | Reach the panel from other machines; its address with key |

Page `Map`: the map file and the map, then the preset, then what Follow and drops offer, separated:

| Par | Purpose |
|---|---|
| `Mapfile` | Map table file, default `presets/_working.map.tsv`; relative inside the project folder (forward slashes), else absolute. Empty: the map lives only in `table_map` |
| `Root` | COMP the target paths are relative to (default: the parent) |
| `Page`, `Pages` | Current page and page count |
| `Layer` | Current layer, from 1 (the base) to one past the last, like `Page`; a hold shows another |
| `Unbound` | Targets that bind nothing: not found, or an action on an encoder or fader |
| `Preset` | Current preset, a menu of `Live (no preset)` and the preset names; a pick recalls it. Empty: the live state |
| `Changemarks` | Change Marks (default on): off hides `changed` and `differs`; warnings stay |
| `Builtinpars` | On (default): Follow and operator drops also map built-in pars; off: custom only |
| `Pollalways` | Poll 4 times a second also without Follow, for pars joining groups |
| `Followclosegaps` | Follow Close Gaps: lay out the auto group's pars again without gaps |

Page `Device`:

| Par | Purpose |
|---|---|
| `Profile` | Profile table, synced with its file; a table on `in_profile` replaces it |
| `Relativeencoders` | Encoders send ticks instead of positions; counts only on a driver that supports it |
| `Ledminencoder`, `Ledminbutton` | LED level at position 0 / button off (0..1, default 0.15) |

Page `Dev`: work on midimap itself; not in the exported tox ([export](export.md#export)):

| Par | Purpose |
|---|---|
| `Exporttox` | Export Tox: writes `midimap.tox` to `Exportpath`; logs the file or the failure |
| `Exportpath` | Export Path (file save): default `<midimap.tox folder>/dist/midimap.tox`, shown relative to the project folder |
| `Rebuildpanel` | Rebuild Panel (under a separator): `npm run build` in `web`, reload the Web Render TOP |

- `Exportpath` default: expression `EXPORT_PATH` (`comp/devpars.py`); no path is stored.
- `Build` updates that default only; a value set earlier stays.
- TouchDesigner offers no file type filter for a custom file par: the picker shows every file.

- Each driver declares `SUPPORT` (`drivers/support.py`): menu label, relative encoders, LED floors, port naming, profile.
- `LED_PARS`: one `Ledmin<kind>` per kind with a floor on any driver; defaults from its first driver.
- Default of `Profile`: that of the default driver, the first of `Driver`. `Inport`, `Outport` default empty.
- A port par change restarts the device (`parexec_midimap`, `Load`).
- `Inportused`, `Outportused` exist after `Build`; before it the ports in use are not shown.

- The web panel offers the rest of the map and preset work: those pars sit on `Map`, not `Midimap`.
- `Build` moves a par to another page by destroying and recreating it: it comes back at its default.
- Port menus: `menuSource` `tdu.ParMenu(sysinfo.MIDIInputs)` / `MIDIOutputs`, read each time a menu opens.
- A device plugged in or unplugged while TouchDesigner runs updates the menu; the par value stays.
- A name not in the menu is kept as typed: the MIDI operators open it as before.
- Page `Controls`: one par per control, bound to its target on the current page.
- An unbound control par is constant 0 with an empty `bindExpr`.
- `Followclosegaps` acts when a mode shows or hides pars, or a control is cleared or taken.
- `Followclosegaps` (on by default) off: auto rows keep their controls.
- `Pollalways` off: the poll runs while `Followselection` is on or an operator is followed.
- The poll also refreshes preset marks of targets on other pages ([presets.md](presets.md#changes-and-warnings)).
- Device `page.next` / `page.previous` / `page.first` / `page.last`: change the page.
- An encoder LED grows from `Ledminencoder` to the full binding color with its value.
- Button LEDs look dimmer at low levels. XL3 faders have no LED.
- `Panelmode`: the page sets it with `switch`, which sends the state.
- `Panelmode`, `Paneldriveinedit`, `Panelhardwarepositions` set by hand: `fields.changed` sends the state.
- A change of `Preset` recalls it (`fields.changed`); the recall sends the state.
- `Paneldriveinedit`: [values.md](values.md#drive-in-edit). `Panelhardwarepositions`: for every page.
- `Panelwidth`, `Panelheight`, `Panelx`, `Panely`: read by `Panelopen`, written from the open window; not read at start.
- `Rebuildpanel` needs Node; the page header shows `Rebuilding`; a failed build is logged.
- `Panelnetworkaccess` off (default): 127.0.0.1 only. `Panelurl` is read-only.
- `Panelactive` or `Panelnetworkaccess` off closes `window_qr` (`parexec_midimap` of `midimap`, `Share.close`).
- `Status`: `off`, `waiting for the device`, `ready`, `device left host mode`, `reconnecting`, `device not connected`, `no answer from the device`.
- `Controls`: a header per kind (`Encodershead`, `Fadershead`, `Buttonshead`), a separator per row of the device.

## Actions

Page `Actions`: header `Actionshead` (`Drag onto a panel button to map`), then one pulse per action; the preset
actions start a section. Last, in a section: `Actionowners`.

| Par | Label | Action |
|---|---|---|
| `Pagenext` | Next Page | `page.next` |
| `Pageprevious` | Previous Page | `page.previous` |
| `Pagefirst` | First Page | `page.first` |
| `Pagelast` | Last Page | `page.last` |
| `Layerprevious` | Previous Layer | `layer.previous` |
| `Layernext` | Next Layer | `layer.next` |
| `Presetnext` | Next Preset | `preset.next` |
| `Presetprevious` | Previous Preset | `preset.previous` |
| `Presetnew` | New Preset | `preset.new` |
| `Presetsave` | Save Preset | `preset.save` |
| `Presetreset` | Reset Preset | `preset.reset` |
| `Actionowners` | Action Owners | OP list: operators whose pulses are actions |

- Names, labels, order: `ACTION_PARS` from `ACTIONS` (`core/actions.py`); `Build` adds the page.
- Holds (`layer.shift`, `layer.<n>`) have no par: type them as a map target, or set them as a profile default.
- `Build` destroys no undeclared par: a par of a removed action stays until destroyed by hand.
- The help of `Actionshead`: drag a pulse by its label onto a panel button; encoders and faders refuse it.
- No pulse adds or removes a page: pages are added and removed on the panel.
- A pulse runs the action through `Host.act`, as a device button: same undo steps.
- After a pulse the state goes to the panel only when it changed: state table or preset fields.
- A pulse from a script runs its action after that script, not inside it.
- A drop of one of these pars on a button binds its action ([mapping.md](mapping.md#drops)).
- Every action also sits on the menu of a panel button (right click in `edit`).
- `Actionowners`: their pulses are on that menu under the operator name, bind to buttons only, and Follow skips them ([mapping.md](mapping.md#actions)).
- A COMP lists its custom pulses; any other operator its built-in pulses too (`actionPar`).

## Presets

- Model, actions and marks: [presets.md](presets.md).
- `Preset` menu: `menuSource` is `MidimapExt.Presets.menu`: `_live` (label `Live (no preset)`), then the names.
- Code writes `Preset` on recall, new, rename and delete; the live state writes it empty.
- A pick of the current preset is ignored; a pick of empty or `_live` recalls the live state.
- A `Presetfolder` change lists the folder again, clears the note and sends the state to the panel.
- A `Changemarks` change flushes and sends the state (`core/fields.py`).
- `execute_save` (`onProjectPreSave`) writes the current preset or the live state, then sends the state.
- Preset status notes show after `Status` on the panel; `Status` itself is not written.

## Greyed out

| Par | While |
|---|---|
| `Driver` | A table on `in_driver` |
| `Profile` | A table on `in_profile` |
| `Relativeencoders`, `Ledminencoder`, `Ledminbutton` | A driver whose `SUPPORT` lacks it, or a table on `in_driver` |
| `Panelmode`, `Panelhardwarepositions`, `Panelopen`, `Panelwidth`, `Panelheight`, `Panelx`, `Panely`, `Panelkeyrequired`, `Rebuildpanel`, `Panelnetworkaccess` | `Panelactive` off |
| `Paneldriveinedit` | `Panelactive` off, or `Panelmode` `perform` |
| `Panelkey` | `Panelactive` or `Panelkeyrequired` off |
| `Panelurl`, `Panelshowqrcode` | `Panelactive` or `Panelnetworkaccess` off |

## Inputs

- Input 0 (`in_profile`): a profile table in place of `Profile`.
- Input 1 (`in_driver`): a driver table in place of `Driver` ([formats.md](formats.md#driver-table)).
- An empty input counts as unwired.

## Targets

- Control pars bind to their targets; targets stay constant, editable pars.
- A change from device, target UI or script reaches `parexec_midimap`, which sends feedback.
- Toggles read 0 / 1, menus their index on the control pars.
- Pulse targets are pulsed on press and not bound.
- Targets driven by an expression or an export are not written.
- Pars of the midimap COMP are not bound; its `Actions` pars bind their actions instead.
- A renamed or moved owner, or a renamed par, keeps its rows; table and file are rewritten.
- A control par binds its owner by id, only while the owner is at the bound path.
- An owner rename is followed at once: `opexec_targets`, else the next `Flush` (`Mapping.moved`).
- A par rename is followed at the next bind: page change, table change, `Reload`.
- A removed target is listed in `Unbound`; its row binds again when the target is back.
