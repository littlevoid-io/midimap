Status: proposed, not built

# Par names proposal

Custom pars of `surface` (pages `Surface`, `Actions`, `Controls`) and `view` (page `View`). Sources: `comp/pars.py`, `comp/help.py`, `comp/controls.py`, `core/rows.py`.

## Rules

1. Name = group prefix (rule 4) + label, without spaces or punctuation; one capital, then lowercase and digits. No abbreviations.
2. Toggles name what is on, as a noun or short phrase; no leading Show, Enable, Use or Require.
3. Pulses start with a verb. Action pulses keep name `<action id>` and the action's default label: ids live in map files.
4. One prefix per group whose bare words are vague: screen map = `Screen`. Only the name has it; the section header shows it.
5. "Map" means the map table only. Headers: section label + `head`. Read-only pars name what they show.

- Label-only changes where the name already fits: no value to carry over.
- Unchanged: 25 of 48 pars (`Active`, `Driver`, `Profile`, `Ledmin*`, `Reload`, `Status`, `Mapfile`, `Root`, `Page`, `Pages`, `Presetfolder`, `Preset`, `Pollalways`, `Automapped`, `Devicehead`, `Maphead`, 7 action pulses, `Selected` of `view`).

## Names and labels

| Page / section | Name now | Label now | Name proposed | Label proposed | Why (<= 6 words) |
|---|---|---|---|---|---|
| Surface | `Presethead` | Presets | `Presetshead` | Presets | Header rule |
| Surface | `Autohead` | Auto-map | `Automaphead` | Auto-map | Header rule |
| Surface | `Viewhead` | Screen Map | `Screenmaphead` | Screen Map | Header rule |
| Device | `Inport` | MIDI In Port | `Inport` | In Port | Name = label |
| Device | `Outport` | MIDI Out Port | `Outport` | Out Port | Name = label |
| Device | `Relative` | Relative Encoders | `Relativeencoders` | Relative Encoders | Name = label |
| Map | `Missing` | Missing Targets | `Unbound` | Unbound | Also covers actions on encoders |
| Presets | `Marks` | Change Marks | `Changemarks` | Change Marks | Name = label |
| Auto-map | `Follow` | Follow Selection | `Followselection` | Follow Selection | Name = label |
| Auto-map | `Builtin` | Built-in Pars | `Builtinpars` | Built-in Pars | Name = label |
| Auto-map | `Closegaps` | Close Gaps on Par Change | `Closegaps` | Close Gaps | Shorter; help gives the when |
| Screen Map | `Map` | Screen Map | `Screenactive` | Active | Prefix; as `Active` of the device |
| Screen Map | `Mode` | Mode | `Screenmode` | Mode | Prefix; mode of the map only |
| Screen Map | `Editdrive` | Drive in Edit | `Screendriveinedit` | Drive in Edit | Prefix; name = label |
| Screen Map | `Showhardwarepositions` | Show Hardware Positions | `Screendevicepositions` | Device Positions | No verb; "device" as elsewhere |
| Screen Map | `Mapport` | Map Port | `Screenport` | Port | Prefix; "map" is the table |
| Screen Map | `Openmap` | Open Map | `Screenopen` | Open | Prefix |
| Screen Map | `Maprebuild` | Rebuild Map | `Screenrebuild` | Rebuild | Prefix; verb first |
| Screen Map | `Mapkeyed` | Require Key | `Screenkeyrequired` | Key Required | Toggle without verb |
| Screen Map | `Mapkey` | Map Key | `Screenkey` | Key | Prefix |
| Screen Map | `Mapremote` | Map From Network | `Screennetworkaccess` | Network Access | Says what turns on |
| Screen Map | `Mapurl` | Map URL | `Screenurl` | URL | Prefix |
| Screen Map | `Mapqr` | Map QR Code | `Screenshowqrcode` | Show QR Code | Pulse starts with a verb |
| Controls | `Kind<n>` | Encoders, Faders, Buttons | `<Label>head` (`Encodershead`) | unchanged | Header rule; not in the count |

- `Kind<n>` headers: `buildControls` destroys and creates them on the next `Load`; no manual pass.

## Merge, drop, move

| Par | Proposal | Why (<= 6 words) |
|---|---|---|
| Section `Screen Map` (12 pars) | Move to a new page `Screen Map` | `Surface` holds 40 pars |
| `Screenrebuild` | Last in its section, own separator | Developer tool, rarely used |
| `Mapkeyed` + `Mapkey` | Keep apart (merge considered) | Empty key after tox save = new key |

- No par is dropped.
- The page move costs nothing extra: renamed pars are created anyway.

## Menu labels

| Par | Item | Label now | Label proposed | Why (<= 6 words) |
|---|---|---|---|---|
| `Driver` | `generic` | Generic | Generic (no LEDs) | Says what it lacks |
| `Preset` | `_live` | Live | Live (no preset) | Says it is not a preset |

- `Live` is `core/display.py` `LIVE`, also shown on the screen map: the menu needs its own label.

## Help texts

| Name proposed | Help proposed |
|---|---|
| `Driver` | How the surface talks to the device. Generic: any controller its profile describes, without LEDs. A table on the second input replaces it. |
| `Profile` | The device's controls as a tsv file: kind, grid position, MIDI message, LED. A table on the first input replaces it. |
| `Relativeencoders` | XL3 only. On: encoders send steps, not positions. Off: the surface sets their positions. |
| `Ledminencoder` | XL3 only. Encoder LED brightness at the lowest value; it rises to the full binding color at the top. |
| `Reload` | Read the profile and the map again and restart the device. Plugging a device in or out also restarts it. |
| `Status` | What the device is doing, or the last table error. |
| `Mapfile` | The map as a tsv file, kept in step with `table_map`. Empty: the map lives only in `table_map`. Stored relative to the project folder when inside it. |
| `Root` | Map targets are paths relative to this COMP. |
| `Page` | The map page in use. One past the last is an empty page to fill. On the device, Shift + Next Page jumps to the last page, Shift + Previous Page to the first. |
| `Preset` | The current preset. Picking one recalls it; Reset goes back to it; change marks compare against it. Live: no preset, edits kept in their own files. A project save saves it. |
| `Changemarks` | On: the screen map marks controls that differ from the current preset, and a dot shows next to its name. Off: no marks; recall warnings still show. |
| `Followselection` | On: the operator selected in the network editor is auto-mapped (blue), starting at the control selected on the screen map. Off: removes what was not saved to the map. |
| `Builtinpars` | On: auto-map and dropped operators also map built-in pars, except the pages every operator of the family has (Common, Extensions). |
| `Closegaps` | On: when an auto-mapped operator shows or hides pars, or a control is cleared or taken, its pars move up to fill the gaps. Off: each par keeps its control. |
| `Pollalways` | On: check for new pars 4 times a second even without auto-map, so pars an operator gains join its group. Off: check only while `Follow Selection` is on or an operator is auto-mapped. |
| `Screenactive` | The screen map: a web page served on 127.0.0.1 and shown in a Web Render TOP. Off: no server, no browser. |
| `Screendriveinedit` | On: in Edit mode, a button's LED, a fader's track and an encoder's arc drive the control, as in Perform. The rest of the cell still selects and drags. |
| `Screendevicepositions` | On: show where each bound encoder and fader sits on the device, and how far it must move to pick up the value. Off: values only. |
| `Screenport` | Port of the screen map. Each surface COMP needs its own. |
| `Screenkeyrequired` | On: a page needs `Key` in its address to open and connect. Off: anyone who reaches the port can open and drive the map; with `Network Access` on, the whole network. |
| `Screennetworkaccess` | On: other machines can open the screen map at `URL`. Not encrypted: trusted networks only. |
| `Screenurl` | Address of the screen map for other machines, with the key while `Key Required` is on. |
| `Screenshowqrcode` | Open a window with the QR code of `URL`, the link and a Copy button. Needs `Network Access` on. |
| `Screenrebuild` | For work on the page: build it again from `web` (needs Node), then restart its browser and reload it. |
| `Pageprevious` | Show the previous page. (Drop sentence unchanged.) |
| `Presetnext` | Recall the next preset in name order; from Live, the first. (Drop sentence unchanged.) |
| `Presetprevious` | Recall the previous preset in name order; from Live, the last. (Drop sentence unchanged.) |

## Cost

- Rename = create the new par, copy the value, destroy the old one; never the rename dialog (TD crash 2026-11-22).
- `Build` destroys no par: a one-off script copies and destroys; then a save pass of `surface.tox` and `view.tox`.
- Values in the toe to carry over: `Mapkey` (key), `Mapport`, `Map`, `Mode`, `Mapkeyed`, `Mapremote`, `Editdrive`, `Showhardwarepositions`, `Relative`, `Follow`, `Builtin`, `Marks`.
- Tox content: `parexec_surface` watch list of `view`; `webserver`, `webrender` and `lfo_poll` expressions reading old names.
- Python: `pars.py`, `help.py`, `parexec_surface.py` tuples, `view.py`, `share.py`, `access.py` error texts, `mapping.py`, `followed.py`, `marks.py`, `driver.py`; 2 test files.
- Docs and comments: `component.md`, `protocol.md`, `screen-map.md`, `values.md`, `saving.md`, README, PLAN, `web/src`, `spec/protocol.json` descriptions; no protocol field changes.
