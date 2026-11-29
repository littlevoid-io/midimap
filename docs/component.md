# Component

Pars, inputs and targets of the midimap COMP in TouchDesigner. Network: [code.md](code.md#network-of-the-comp).

## Pars

Page order: `Midimap`, `Panel`, `Map`, `Device`, `Actions` ([actions.md](actions.md#page-actions)), `Controls`, `Dev`.

| Page | Par | Purpose |
|---|---|---|
| `Midimap` | `Active` | Off: the device is released (the XL3 leaves DAW mode) |
| `Midimap` | `Autoreconnect` | `Auto Reconnect`, default on: a failed start runs again, 1 s to 30 s apart ([retry](device.md#retry)); off for a project without a controller |
| `Midimap` | `Driver` | Device protocol; `auto` (default): by the ports present ([auto](device.md#automatic-driver)); a table on `in_driver` replaces it |
| `Midimap` | `Inport`, `Outport` | MIDI port names; both empty (default): found by name ([detection](device.md#port-detection)) |
| `Midimap` | `Reload` | Read the device folders and tables again and restart the device |
| `Midimap` | `Status` | Device state, or a table error; then device folders left out |
| `Midimap` | `Driverused` | Read-only: the device in use |
| `Midimap` | `Inportused`, `Outportused` | Read-only: the ports open; empty while closed |
| `Midimap` | `Presetfolder` | Preset folder, default `presets`; empty: the project folder |
| `Midimap` | `Followselection`, `Followedoperator` | Map the current operator (auto group); the followed operator |
| `Midimap` | `Panelactive`, `Panelopen`, `Panelshowqrcode` | Panel on or off; open its window; QR code of `Panelurl` |
| `Panel` | `Panelmode` | `edit` (default) changes the map, `perform` drives controls |
| `Panel` | `Paneldriveinedit` | Default on: LED, track and arc drive in `edit` ([perform](perform.md#drive-in-edit)) |
| `Panel` | `Panelhardwarepositions` | Default on: device position and pickup travel of encoders and faders |
| `Panel` | `Panelport` | Port of the panel server, default 9981 ([server](panel-host.md#server)) |
| `Panel` | `Panelwidth`, `Panelheight`, `Panelx`, `Panely` | Panel window: 1100 x 600 at 410, 240 from the bottom left |
| `Panel` | `Panelkeyrequired`, `Panelkey` | Key required (default on); the key, saved with the project |
| `Panel` | `Panelnetworkaccess`, `Panelurl` | Reach the panel from other machines; its address with key |
| `Panel` | `Panelwarning` | Read-only: set while network access is on without a key |
| `Map` | `Mapfile` | Map file, default `presets/_working.map.tsv`; empty: the map lives only in `table_map` |
| `Map` | `Root` | COMP the target paths are relative to (default: the parent) |
| `Map` | `Page`, `Pages`, `Layer` | Current page, page count, current layer |
| `Map` | `Unbound` | Targets that bind nothing: not found, or an action on an encoder or fader |
| `Map` | `Preset`, `Changemarks` | Current preset (empty: live state); change marks (default on) |
| `Map` | `Builtinpars` | On (default): Follow and operator drops also map built-in pars |
| `Map` | `Pollalways` | Poll 4 times a second also without Follow, for pars joining groups |
| `Map` | `Followclosegaps` | Lay out the auto group again without gaps (default on) |
| `Device` | `Devicefolder` | The project's device folders, default `devices` ([device folders](device.md#device-folders)) |
| `Device` | `Profile` | Profile table, synced with its file; a table on `in_profile` replaces it |
| `Device` | `Relativeencoders` | Encoders send ticks; only on a driver that supports it |
| `Device` | `Ledminencoder`, `Ledminbutton` | LED level at position 0 or button off (0..1); default: the floor of the driver in use |
| `Dev` | `Version`, `Build` | Read-only: version of the running code; `source` or the commit of an exported tox |
| `Dev` | `Versionnote` | Read-only: the version the COMP was saved with, while it differs from `Version` |
| `Dev` | `Exporttox`, `Exportpath` | Write the standalone tox ([export.md](export.md)) |
| `Dev` | `Rebuildpanel` | `npm run build` in `web/`, then reload the Web Render TOP |

- Paths of `Mapfile`, `Presetfolder`, `Devicefolder`: relative inside the project folder (forward slashes), else absolute.
- `Inport`, `Outport`: menus of the ports TouchDesigner sees, read each time a menu opens; free text kept.
- One port set by hand: that pair, as set; the other side has no port.
- A port par change restarts the device (`parexec_midimap`, `Load`).
- `Status`: `off`, `waiting for the device`, `ready`, `device left host mode`, `reconnecting`, `device not connected`, `no answer from the device`.
- `Layer`: from 1 (the base) to one past the last; a hold shows another ([layers.md](layers.md)).
- `Preset` ([presets.md](presets.md)): menu `menuSource` `MidimapExt.Presets.menu`: `_live` (label `Live (no preset)`), then the names.
- Code writes `Preset` on recall, new, rename and delete; the live state writes it empty.
- A pick of the current preset is ignored; a pick of empty or `_live` recalls the live state.
- Start and a `Presetfolder` change list the folder again, clear the note and send the state.
- Each driver declares `SUPPORT` (`drivers/support.py`): menu label, relative encoders, LED floors, port naming.
- `LED_PARS`: one `Ledmin<kind>` per kind with a floor on any built-in driver (`LIT`).
- `Driver` lists `auto`, then the device folders, built in and of `Devicefolder` (`lcxl3` first), then `generic`.
- Default of `Profile`: expression `MidimapExt.ProfileFile()`, the profile of `Driverused`.
- `Driver` `generic`: no profile until `Profile` is set or a table is on `in_profile`.
- Default of `Ledmin<kind>`: expression `MidimapExt.Support().floors.get(<kind>, 0.0)`; a set value wins.
- Both follow `Driverused` and the device folders (`tdu.Dependency` in `td/comp/driver.py`).
- A COMP saved without `Devicefolder`, `Driverused` or `auto` builds its pages at start (`outdated`).
- `Panelwidth`, `Panelheight`, `Panelx`, `Panely`: read by `Panelopen`, written from the open window.
- `Panelmode`, `Paneldriveinedit`, `Panelhardwarepositions`, `Preset`, `Changemarks` set by hand send the state.
- `Pollalways` off: the poll runs while `Followselection` is on or an operator is followed.
- `Exportpath` default: expression `EXPORT_PATH` (`td/comp/devpars.py`); no path is stored.
- `Rebuildpanel` needs Node; the page header shows `Rebuilding`; a failed build is logged.
- `Build` adds missing pars; a par found on another page comes back at its default.
- `Build` destroys no undeclared par: a removed par stays until destroyed by hand.

## Greyed out

| Par | While |
|---|---|
| `Driver` | A table on `in_driver` |
| `Profile` | A table on `in_profile` |
| `Relativeencoders`, `Ledminencoder`, `Ledminbutton` | A driver without that support, or a table on `in_driver` |
| `Panelmode`, `Panelhardwarepositions`, `Panelopen`, `Panelwidth`, `Panelheight`, `Panelx`, `Panely`, `Panelkeyrequired`, `Rebuildpanel`, `Panelnetworkaccess` | `Panelactive` off |
| `Paneldriveinedit` | `Panelactive` off, or `Panelmode` `perform` |
| `Followclosegaps` | `Followselection` off and no followed operator |
| `Panelkey` | `Panelactive` or `Panelkeyrequired` off |
| `Panelurl`, `Panelshowqrcode` | `Panelactive` or `Panelnetworkaccess` off |

## Inputs

- Input 0 (`in_profile`): a profile table in place of `Profile`.
- Input 1 (`in_driver`): a driver table in place of `Driver` ([formats](formats.md#driver-table)).
- An empty input counts as unwired.

## Controls and targets

- Page `Controls`: one par per control, bound (`bindExpr`) to its target on the current page.
- An unbound control par is constant 0; headers per kind, a separator per device row.
- Targets stay constant, editable pars; nothing is added to their COMPs.
- Toggles read 0 / 1, menus their index; pulse targets are pulsed on press, not bound.
- Targets driven by an expression or an export are not written.
- Pars of the midimap COMP are not bound; its `Actions` pars bind their actions.
- A control par binds its owner by id, only while the owner is at the bound path.
- Renamed or moved owners and renamed pars keep their rows ([renames.md](renames.md#coverage)).
- A removed target is listed in `Unbound`; its row binds again when the target is back.
