# Saving the toxes

How `midimap.tox` and `td/panel/panel.tox` are saved without project state, and the check that guards them. What a save writes: [saving](saving.md#where-data-lives).

- A save of the COMP in a consumer project writes that project's state into the library's `midimap.tox`.
- So save the toxes only from a development instance of `midimap`, in a default state: no project paths, no key.
- `Rebuildpanel` finds `web/` beside `src/` of the clone (submodule or junction); an exported tox has none.

## Saved state

What a clean save leaves in the toxes:

| Par or operator | Saved | Why |
|---|---|---|
| `Panelkey` | Empty | A new key is made at the next start (`ensureKey`) |
| `Mapfile` | Its default | The map file of the project that loads the tox |
| `table_map` | Empty (expected) | `Load` fills it with the default rows of the profile a frame later |
| `Inport`, `Outport` | Empty | Port names of this machine; the XL3 is found by name |
| `Panelport` | 9981 (default) | It moves up when another program serves it |
| `Actionowners` | Empty | Operators of this project |
| `Status`, `Inportused`, `Outportused`, `table_device` | Empty | Device state of this machine |
| `Driver`, `Profile`, `Ledmin<kind>` | Their defaults | `auto`; the profile and floors of the device in use |
| `Preset`, `Page`, `Layer` | Empty, 1, 1 | The live state; no preset recalled |
| `Version`, `Build` | `src/midimap/version.py`, `source` | Read-only pars of page `Dev` |
| `Versionnote` | Empty | Written at each start; set only while the saved version differs |

## Notes and the key

- Notes of step 1 live in TouchDesigner memory across the step calls: an attribute on `sys`.
- The key: only inside a function or on `sys`, never in a file, a DAT or the textport.
- Never in a module-level variable of an MCP `execute_code` call: the tool returns module-level variables.
- Step 12 deletes the notes and the key (`del sys.<name>`).

## Steps

Run each step in its own script call:

1. Copy the map file. Note `Mapfile`, `Followselection`, `Page`, `Layer`, `Panelnetworkaccess`, `Panelmode`, `Paneldriveinedit`, `Presetfolder`, `Preset`, `Changemarks`, `Panelkey`, `Panelkeyrequired`, `Inport`, `Outport`, `Panelport`, `Actionowners`, `Selected` of `panel`, whether `window_panel` is open.
2. Close `window_panel`; set `w`, `h` of `panel` and `winw`, `winh` of `window_panel` to 1100 x 600, `winoffsetx`, `winoffsety` to 410, 240, and `Panelx`, `Panely`, `Panelwidth`, `Panelheight` to their defaults. Set `Panelmode` `edit`, `Paneldriveinedit` on, `Presetfolder` to a folder without presets (empty is the project folder). Set `Inport`, `Outport` empty (the device restarts; the XL3 is found by name).
3. Set `Preset` empty (the live state; the pick recalls nothing).
4. Turn `Followselection` off: this ends the auto group, its rows not saved to the map are gone (`core/fields.py`). `Followedoperator` still set: `Host.undo.commit(Host.groups.release())` of `MidimapExt`. Turn `Panelnetworkaccess` off, set `Page` 1, `Layer` 1, `Selected` empty.
5. Turn `Panelkeyrequired` on; set `Panelkey` empty and `Mapfile` empty (detaches `table_map`).
6. Clear `table_map`: `Load` fills it with the default rows of the profile.
7. Set `Presetfolder` to its default `presets`; `Preset` stays empty.
8. Check: no errors, `Panelurl` empty, `Followedoperator` empty, default rows in `table_map` and `table_bindings`, `window_qr` and `window_panel` closed, `Changemarks` on, `mousewheel` and `sizefromwindow` of `panel` on, every DAT `file` par and `externaltox` of `panel` evaluate to a file below `td/`.
9. Move the map file out of its folder. Save `panel`; then, in one call: clear `table_map`, set `Mapfile` to its default, `Panelport` to 9981, `Actionowners`, `Status` and `Versionnote` empty, close the ports (`Ports(<midimap>).close()` of `td/comp/ports.py`, as the export does), save `midimap`, set `Panelport` and `Actionowners` back, `Mapfile` empty.
10. Move the map file back; set `Mapfile` back; compare the map file with its copy.
11. Set `Presetfolder` to the folder without presets, then `Preset` (finds no files, recalls nothing), then `Presetfolder` (current without a recall).
12. Set the other pars back, also `Changemarks`, `Inport`, `Outport`, `Panelkey`; pulse `Reload` (writes `Status`, opens the ports); pulse `Panelopen` only when `window_panel` was open; delete the copy and the notes.
13. Run `python tools/toxcheck.py`: it must report the toxes clean ([check](#check)).

- Step 9 in one call: `Panelport` and `Actionowners` never reach a cook with their save values.
- The device rewrites `Status` and the ports on any event: so they are set in the save call; `Reload` restores them.

## Check

`tools/toxcheck.py` fails (exit 1) when a tox holds project state:

| Problem | Where |
|---|---|
| `Panelkey is set`: a value or an expression; the value is never printed | Any `.parm` file of the tox |
| Absolute path: drive letter (`C:/`, `C:\`), `/Users/`, `/home/` | Any file of the tox; with line and par |
| `Version` other than `src/midimap/version.py` | Top COMP of `midimap.tox` |
| `Build` other than `source` (an export holds a commit) | Top COMP of `midimap.tox` |

| Command | Checks |
|---|---|
| `python tools/toxcheck.py` | The tracked toxes as in the working tree |
| `python tools/toxcheck.py --staged` | The staged content of the toxes added or changed in the index |
| `python tools/toxcheck.py <file>...` | The given toxes |

- Reads a tox with `toeexpand.exe` of the TouchDesigner install changed last (`C:/Program Files/Derivative/TouchDesigner*/bin`).
- No TouchDesigner: exits with an error. `--staged` with no tox staged passes without it.
- Local only: CI has no TouchDesigner, so `.github/workflows/midimap.yml` runs only `tests/test_toxcheck.py`.
- The tox container is not readable with the standard library: no known header, uniform bytes.
- Not checked: `Inport`, `Outport`, `Panelport`, `Actionowners`, `Status`; machine values that step 9 resets.

## Hook

- Opt-in, in the midimap clone (`vendor/midimap` of a project): `git config core.hooksPath tools/hooks`.
- `tools/hooks/pre-commit`, `pre-merge-commit`: Python launchers of `tools/toxcheck.py --staged`.
- They need `python` (3.11 or later) on `PATH`; Git for Windows runs them by their shebang.
- `core.hooksPath` replaces the hooks of `.git/hooks`. Off: `git config --unset core.hooksPath`.
- Merges on GitHub are not checked: CI cannot read a tox.
