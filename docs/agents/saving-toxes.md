# Saving the toxes

`midimap.tox` and `td/panel/panel.tox` are binary, and a save writes whatever the COMP holds at that moment: the project's map path, its ports, its panel key. This runbook brings a development instance of `midimap` to a default state, saves both toxes, and puts your state back. Never save them from a consumer project.

See also: [tox check and git hook](../dev/release.md#tox-check), [TouchDesigner host](../dev/touchdesigner-host.md).

## What a clean tox holds

- Off: `Panelsecure` (`secure` of `webserver` then evaluates off).
- Defaults: `Mapfile`, `Presetfolder`, `Driver`, `Profile`, `Ledmin<kind>`, `Panelport` (9981), `Page` and `Layer` 1.
- Empty: `Panelkey`, `Preset`, `Inport`, `Outport`, `Actionowners`, `Status`, `Versionnote`, `Inportused`, `Outportused`, `table_device`.
- `table_map` is saved empty; `Load` fills it with the profile's default rows a frame later.
- `Version` and `Build`: `src/midimap/version.py` and `source`.
- The check covers key, absolute paths, `Version` and `Build` only; the rest depends on these steps.

## The key and your notes

- Keep the notes of step 1 in TouchDesigner memory across the calls: an attribute on `sys`.
- The key lives only inside a function or on `sys`: never in a file, a DAT or the textport.
- Never in a module-level variable of an MCP `execute_code` call: the tool returns those.

## Steps

Run each step in its own script call:

1. Copy the map file. Note `Mapfile`, `Followselection`, `Page`, `Layer`, `Panelnetworkaccess`, `Panelsecure`, `Panelmode`, `Paneldriveinedit`, `Presetfolder`, `Preset`, `Changemarks`, `Panelkey`, `Panelkeyrequired`, `Inport`, `Outport`, `Panelport`, `Actionowners`, `Selected` of `panel`, whether `window_panel` is open.
2. Close `window_panel`; set `w`, `h` of `panel` and `winw`, `winh` of `window_panel` to 1100 x 600, `winoffsetx`, `winoffsety` to 410, 240, and `Panelx`, `Panely`, `Panelwidth`, `Panelheight` to their defaults. Set `Panelmode` `edit`, `Paneldriveinedit` on, `Presetfolder` to a folder without presets (empty is the project folder). Set `Inport`, `Outport` empty (the device restarts; the XL3 is found by name).
3. Set `Preset` empty (the live state; the pick recalls nothing).
4. Turn `Followselection` off: this ends the auto group, its rows not saved to the map are gone (`core/fields.py`). `Followedoperator` still set: `Host.undo.commit(Host.groups.release())` of `MidimapExt`. Turn `Panelnetworkaccess` and `Panelsecure` off, set `Page` 1, `Layer` 1, `Selected` empty.
5. Turn `Panelkeyrequired` on; set `Panelkey` empty and `Mapfile` empty (detaches `table_map`).
6. Clear `table_map`: `Load` fills it with the default rows of the profile.
7. Set `Presetfolder` to its default `presets`; `Preset` stays empty.
8. Check: no errors, `Panelurl` empty, `Followedoperator` empty, default rows in `table_map` and `table_bindings`, `window_qr` and `window_panel` closed, `Changemarks` on, `mousewheel` and `sizefromwindow` of `panel` on, every DAT `file` par and `externaltox` of `panel` evaluate to a file below `td/`.
9. Move the map file out of its folder. Save `panel`; then, in one call: clear `table_map`, set `Mapfile` to its default, `Panelport` to 9981, `Actionowners`, `Status` and `Versionnote` empty, close the ports (`Ports(<midimap>).close()` of `td/comp/ports.py`, as the export does), save `midimap`, set `Panelport` and `Actionowners` back, `Mapfile` empty.
10. Move the map file back; set `Mapfile` back; compare the map file with its copy.
11. Set `Presetfolder` to the folder without presets, then `Preset` (finds no files, recalls nothing), then `Presetfolder` (current without a recall).
12. Set the other pars back, also `Changemarks`, `Inport`, `Outport`, `Panelkey`; pulse `Reload` (writes `Status`, opens the ports); pulse `Panelopen` only when `window_panel` was open; delete the copy, the notes and the key (`del sys.<name>`).
13. Run `python tools/toxcheck.py`: it must report the toxes clean.

- Step 9 is one call so `Panelport` and `Actionowners` never reach a cook with their save values.
- The device rewrites `Status` and the ports on any event: hence set in the save call, restored by `Reload`.
