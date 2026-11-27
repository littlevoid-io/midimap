# Terms

Terms of midimap and the scope of what it does. Layers: [architecture.md](architecture.md).

## Terms

| Term | Meaning |
|---|---|
| midimap | This library and its COMP; the hardware side, for any controller |
| host | What runs `core` and serves the panel: TouchDesigner, or a browser (Pyodide, Web MIDI) |
| panel | The web page of midimap; in TouchDesigner also its COMP `panel` |
| driver | IO for one device (`lcxl3`, `generic`) |
| profile | The device layout file (`devices/<id>/profile.tsv`) |
| map | The bindings table: `table_map`, `Mapfile` |
| mapping | Controls to parameters and actions: the map, Follow, pages |
| target | A parameter, `<owner>:<parameter>`, or an action |
| page | One full set of bindings for the controller |
| layer | Rows laid over the base rows while shown ([layers.md](layers.md)) |
| group | Rows of the map with the same `group` cell |
| Follow | Mapping of the selected operator or folder: the auto group (`Followselection`) |
| manual, auto | Rows from the map; rows made by Follow (in memory, manual wins) |
| preset | Manual map rows and their values, two tsv files, recalled on demand |
| live state | midimap without a current preset (`Live`, files `_live.*`) |
| plan | An edit as the map before and after; applied by `Undo.commit` as one undo step |
| action | A target that runs a function: `page.*`, `preset.*`, `layer.*`, a flagged pulse ([actions.md](actions.md)) |

## Scope

- Input: MIDI events; value math in Python per event; no smoothing.
- `Mapfile` is the working copy of the map; presets are separate files.
- No aliases or migration code for renamed pars, files or targets.
- `Panelurl` and the QR code are made on this machine; the key is sent nowhere.
- The panel is a production tool used offline: page size is no concern.
