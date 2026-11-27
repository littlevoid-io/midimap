# Code map

Folders and modules. Layers: [architecture.md](architecture.md).

- Python paths in the docs are relative to the package folder `src/midimap`; `spec/`, `tests/`, `tools/`, `web/` sit in the repo root.

## core/ (no TouchDesigner)

| Module | Content |
|---|---|
| `tables` | tsv rules |
| `profile` | `Control`, `parseProfile` |
| `rows` | `Row`, `parseMap`, `toCells`, `renamed`, `pinned`, `renumbered`, `withPageMoved`, `withoutPage` |
| `actions` | `ACTIONS`, `ACTION_PARS`, `HOLDS`, `STEPS`, `SHIFTED`, `isAction`, `presetName`, `layerCell`, `heldLayer`, `actionLabel`, `Listed`, `available` |
| `menu` | `assigned`: an action from a button's menu on every page of the layer shown, or of the Shift layer |
| `layers` | `within` (rows of one layer), `joined` (merged back), `layerCount`, `stepped` |
| `holds` | `Holds`: held holds (`press`), the active one, a pick's pause, the layer shown (`shown`) |
| `events` | `Input`, `Write`, `Action`, `Result`, `State` |
| `params`, `values` | `Param`, `Binding`; value math |
| `easing` | `EASINGS`: the mapping curves by name (`<Family>.<In, Out, InOut, OutIn>`, `Linear.None`) |
| `pages` | `bindings`, `binds` (actions on buttons only), `missing`, `layered`, `composed` (a layer over the base), `shown`, `pageNote`, `shownAfterRemoval` |
| `paging` | `Pages`: `turn`, `move`, `remove`, `act` (`page.next`, `previous`, `first`, `last`) as plans |
| `display` | `titleLines`: resting text of the device display; `LIVE` |
| `automap` | `Group`, `lay`, `settled`, `gathered`, `joined` |
| `groups` | `Groups`: `add`, `move`, `sort`, `remove`, `ungroup`, `color`; auto group `restart`, `resort`, `release` |
| `edit` | `assign`, `clear`, `colored`, `grouped`, `packed`, `shifted`, `remapped` |
| `editing` | `Edits`: `assign`, `move`, `pack`, `clear`, `color`, `gather`, `loosen`, `restore` as plans |
| `colors` | `PALETTE`, `fresh`, `tinted` |
| `defaults` | `defaults` (rows of a new map), `restored` |
| `lights` | `Light`: type, steps, index (a switch: on), origin of a binding; `level`: how lit its LED is |
| `pins` | `pin`, `unpinned`, `consolidated`, `displaced`, `pinnedGroups` |
| `pinning` | `Pins`: `bindings`, `group`; a refused pin is a plan with a `note` |
| `joins` | New pars of operators with a group: `grown`; `Joins.check` as a plan |
| `session` | `Session`: bindings, control positions, states, encoder sync (`syncs`, `forget`); `input` (device), `drive` (page) |
| `flashes` | `Flashes`: pulses and actions lit while held or read on, and for `FLASH` from a press, write or action run (`fire`) |
| `presses` | `Presses`: the bindings each button press reached (`take`) |
| `drive` | What one binding does with an input: `acted`, `pressed`, `moved`, `written`, `switched` (a switch on an encoder or fader), `based`, soft takeover |
| `snapshot` | `stateCells`, `snapshot`, `bindingCells`, `bound` |
| `preview` | `changes` |
| `protocol` | The messages as typed dicts |
| `owners` | `driven`: parameter targets of a target's rows, for `open` |
| `paths` | `collapsed`: a path relative to the project folder |
| `presets` | Values file: `parseValues`, `valueCells`, `formatted`, `captured`, `writes`, `renamedPreset` |
| `marks` | `differs`, `changedTargets`, `sameRows`, recall warnings (`missed`, `kept`, `warned`), `lighted` |
| `captures` | `capture`: the values of found, writable, capturable targets |
| `presetmarks` | `Marks`: `changed` cells, `differs` (toggle `Changemarks`), `stale`, recall warnings, lit `preset.<name>` buttons |
| `folder` | `Folder`: listing (`scan`), `keepLive`, file writes, deleted files, `retarget` |
| `library` | `Library(Folder)`: current preset in memory, `create`, `duplicate`, `save`, `saveProject`, `rename`, `unsent` |
| `recalls` | `Recalls(Library)`: `settle` applies a preset plan; `bound` |
| `presetplans` | `Presets(Recalls)`: `recall`, `reset`, `revert`, `remove`, `act`, `pick` as plans |
| `names` | Preset names: `LIVE`, `listed`, `taken`, `nameNote`, `numberedName`, `freeName`, `copyName`, `stepped` |
| `clipboard` | `Clip`, `copied`, `offsets`, `landing`, `landed`, `pasted`: copy and paste of rows |
| `ports`, `storage` | `Targets`, `Owners`, `Ports`; `Store`, `Files`, `History` ([ports.md](ports.md)) |
| `device`, `surface` | Ports `Device` (with `Driver`) and `Surface`: the MIDI device, the tables and pages |
| `memory`, `memorysurface`, `registry` | In-memory ports: `MemoryStore`, `MemoryFiles`, `MemoryHistory`, `MemoryDevice`; `MemorySurface`; `Registry` |
| `clock` | `Clock`: `now` and `later` of `MemoryDevice`, moved by `advance` |
| `live` | `Live`: `bind`, `flush`, `forget`, `relight`, `sendState`; owns `connection` and `feedback` |
| `host` | `Host(Live)`: the parts; `load`, `connect`, `start`, `reconnect`, `take`, `decode`, `receive`, `input`, `drive`, `act`, `apply`, `poll` |
| `connection` | `Connection`: start, readiness, reconnect after `SETTLE` (0.5 s), status text; the time model |
| `sharing` | `Sharing`: another host on the device by identity requests; `SHARED` note of the status |
| `detection`, `candidates` | `Detection`: the ports of a start, found pairs tried in turn (`TRY`); `pairs`: ranked by `Naming` |
| `fields` | `FIELDS`, `changed`: a store field the host program set (`Page`, `Layer`, `Preset`, ...) |
| `feedback` | `Feedback`: states, positions and title sent to the device when changed; `forget`; called while ready only; `placed` |
| `writes` | `applied`: the write loop of `Host.apply`; `acted`: an action's plan; a layer step has none |
| `messages` | `receive`: page messages (`ToHost`) applied to the host; `stateOf`, `bindingsOf` |
| `tells` | `Tells`: `bindings` and `state` to the pages at the end of a frame, when changed; `publish` |
| `requests`, `presetrequests` | Protocol edits `act` and `update` as plans; preset recalls, file actions, preset fields of `state` |
| `drops`, `drags` | `Dropped` items as plans, a preview's answer, `refusal`; `Drags`: hover, drop, `hit` |
| `clips` | `Clipboard`: the copy in memory; `paste` as a plan with values, refused in `perform` |
| `hints`, `notes` | `unsorted`, `restorable`, `unpinnable`; footer notes of a drop and of refusals |
| `state` | `Rows`, base of `Mapping`: map rows (`all`), rows of the layer shown (`rows`, `merged`), auto group, `state`, `apply`, `unchanged`, `page`, `current`, `layer`, `shifted`, `lens`, `pick`, `step`, `layers` |
| `mapping` | `Mapping(Rows)`: found targets (`found`), `retarget`, `moved`, `resolve`, `paged`, `poll` |
| `followed` | `Followed`: the auto group of the operator `Owners.current` returns, with the operators nested in it (`Owners.nested`) |
| `plans` | `Plan`, `plan` (rows of the layer shown), `whole` (every row), `changed`; a plan can show a page |
| `undo` | `Undo.commit`: a plan as a `History` step; a page it shows is set, then flushed; after an undo or redo the state goes to the panel while unsent |
| `texts` | Preset texts on `Files`: `parsedPreset`, `renamePreset`, `renamePresets` |

## drivers/ (no TouchDesigner)

| Module | Content |
|---|---|
| `generic` | `Generic`: any profile, set up by its `Settings` |
| `settings` | `Settings`, `parseSettings`: the driver table |
| `lcxl3` | Launch Control XL 3 |
| `identity` | MIDI identity request `REQUEST`; `decode` of requests and answers |
| `support` | `Support`: what a driver supports (`SUPPORT` of each driver); `Naming`: its port names |
| `catalog` | `DRIVERS` of the menu `Driver`, `SUPPORTS`, `DEFAULT`, `RELATIVE`, `FLOORS`, `lit` |

## comp/ (parts of `MidimapExt`)

| Module | Content |
|---|---|
| `binder` | `Binder`, base of `MidimapExt`: `Host` on the TouchDesigner ports; `Bind`, `Receive`, `Drive`, `Poll`, `Flush` delegate |
| `surface` | `CompSurface`: `table_bindings`, `table_state`, page `Controls`, `PanelExt.Link`, frame end |
| `help` | Help texts of the pars |
| `device` | `Device`: the Device port only; `configure`, `chosen`, `scan`, `open`, `close`, `show` (`Status`), `later`, `now`, `send` |
| `driver` | `Driver`: the driver of `Driver` or of `in_driver`; `settings`, `configure`, `relative`, `current` |
| `ports` | `Ports`: `Inport`, `Outport`, `table_device`, whether the MIDI operators opened the ports, `Inportused`, `Outportused` |
| `targets` | `find`, `address`, `describe`, `read`, `write`; `ParTargets`: the Targets port |
| `owners` | `NetworkOwners`: the Owners port; `offered` pars, `COMMON` |
| `store` | `ParStore`: the Store port on `table_map`, `Page`, `Pages`, `Layer`, `Preset`, `Panelmode`, `Selected` |
| `tables` | `cells`, `fill` of a table DAT |
| `undo` | `UndoStack`: the History port on the undo stack of TouchDesigner |
| `pars` | Page `Midimap`: sections, enable expressions; page `Actions` with `Actionshead`; `PAGES` order |
| `devpars` | Page `Dev` (`buildDev`): `Exporttox`, `Exportpath`, `Rebuildpanel`; `DEVELOPMENT`, `EXPORT_PATH`, `exportPath`, `dropDev` |
| `panelpars` | Section `Panel` of page `Midimap` (`startPanel`), page `Panel`; `MODES` of `Panelmode`, `PANEL_URL` |
| `pagepars` | Pages `Map` (`buildMap`, with `Mapfile`, `MAP_FILE`) and `Device` (`buildDevice`); `LED_PARS` |
| `controls` | Page `Controls`: one par per control, `controlPar`, `bindExpression`, `controlLayout`, `bindControls`; `laidOut` skips a rebuild |
| `files` | `FolderFiles`: the Files port on the preset folder (atomic writes); `presetFolder`, `collapse` |

## Root of the folder

- `midimap.py`: `MidimapExt(Binder)`: `Load`, `Changed`, `Reconnect`, `Relight`, `StartPresets`, `Save`, `Export`.
- `Load`: `Host.load`, then `Host.connect`; an invalid table shows in `Status` (`Connection.note`).
- `Changed`: a table of `datexec_tables`; `table_map` holding the rows bound loads nothing.
- An edit writes `table_map` and binds at once: one bind per edit and per recall.
- `Host.apply`: the one write entry of values and actions ([values.md](values.md#write-path)).
- `parexec_midimap`: store fields go to `fields.changed`, `Actions` pulses to `Host.act`.
- `Drive`: a control input from the page; `PanelExt` calls it in `perform`, in `edit` with `Paneldriveinedit`.
- `MidimapExt` members: `Host`; its parts as `Map`, `Edits`, `Groups`, `Pages`, `Pins`, `Presets`, `Undo`, `Clipboard`.
- `*_callbacks.py`, `*exec_*.py`, `execute_devices.py`, `execute_save.py`: callbacks of the COMP.

## panel/ (panel COMP)

| Module | Content |
|---|---|
| `panel.py` | `PanelExt`: sockets through `Link` (`WebLink`, `weblink/`); messages to and from the host (`core/messages`) |
| `access.py` | No TouchDesigner: the HTTP answer, the key check |
| `mouse.py` | `Mouse`: mouse, wheel and right click (`menu`) of the panel COMP for the page; `pointer` while held |
| `drops.py` | `dropped`: TouchDesigner drag items as core `Dropped` |
| `qr.py`, `rebuild.py` | `qrImage`, `Rebuildpanel` (build as a ThreadManager task) |
| `port.py` | No TouchDesigner: `free`, the first port no program serves (`PanelExt.Claim`) |
| `loading.py`, `loading.html` | No TouchDesigner: the page served while the build runs or after it failed |
| `share.py` | `Share`: `window_qr` of `Panelurl`, its link and copy |
| `view.py` | `View`: held frame while the size changes, looks until the live page is back ([size](panel.md#size)) |
| `size.py` | `Resize`: the page at the pixel size of the panel, paced (`Pace`, `clamp`) |
| `stall.py` | `Release`, `framed`: when the live page shows again; TouchDesigner/CEF stall workaround (repaint requests) |
| `place.py` | `Place`: `window_panel` opened at `Panelx`, `Panely`, `Panelwidth`, `Panelheight`; its place stored back |
| `panel.html`, `error.html` | The built page; the error page |

## base/ (TouchDesigner host helpers)

- Import root `midimap`: `src/midimap` with an empty `__init__.py`; no littlelib import.
- Importable once the folder that holds `midimap/` is on `sys.path` (tests: `pythonpath` of `pyproject.toml`), or installed.
- No stand-in package module: `import midimap` loads the real package outside TouchDesigner too.
- `spec/record.py` puts the repo root and `src` on `sys.path` (`importable`).

| Module | Content |
|---|---|
| `extension` | `Extension`: base of `Binder` and `PanelExt` (`ownerComp`, logger `midimap.<class>`, `ParamManager`); `getExtension`, `requireExtension` |
| `params` | `setIfChanged`, `requirePar`, `sortPage`, `orderPages`, `sortPages`; `ParamManager` (custom pars created once, updated on a difference) |
| `td`, `td.pyi` | TD globals for modules loaded with `import`, resolved from `__main__` |
| `threads` | `getThreadManager`: the ThreadManager of `TDResources`, typed |

## weblink/ (web link, host side)

- `WebLink` (`link.py`), `Codes`, `PanelCursor`, `painted`: [README](../src/midimap/weblink/README.md).
- Page side: `web/src/weblink/`; tests `web/tests/weblink/`.

## export/ (standalone tox)

| Module | Content |
|---|---|
| `bundle` | No TouchDesigner: `rename`, `embedded` (DAT texts), `closure` (modules imported), `archive` (the zip); `PRIVATE` |
| `importer` | Standard library only: `ZipFinder`, `install`, `uninstall`; copied into the tox as a Text DAT |
| `build` | `export`: the inert copy (`stage`, page `Dev` dropped), `save`, `discard` ([export.md](export.md)) |
| `defaults`, `library` | Pars put back to their defaults in the saved file; file expressions (`fileFolder`) found and cleared |

## web/ and browser/

- Panel page (`web/src`): [web.md](web.md#code).
- Browser host (`browser/`, `web/src/host`, `web/src/adapters`, `web/build`, `web/scripts`, demo): [browser.md](browser.md#code).
- Package (`web/src/index.ts`, `vite.library.ts`, `rolldown.config.ts`, `web/README.md`): [package.md](package.md).

## Shared and tests

- `profiles/`: device profiles. `spec/protocol.json`: messages.
- `spec/actions.json`, `styles.json`, `curves.json`, `palette.json`: tables; `spec/generate.py` writes them into `core/spec.py`.
- Curve names of `curves.json` come from `core/easing` (written by `generate.py`); the little-dialkit names are hand-kept.
- `spec/vectors/<kind>.json`: cases shared with the web port.
- `spec/traces/<scenario>.json`: event traces recorded by `spec/record.py` from `spec/scenarios.py` (`spec/trace.py`, `spec/observer.py`).
- 14 scenarios; input kinds `midi`, `panel`, `drop`, `history`, `follow`, `field`, `act`, `relight`, `wait`, `load`, `reconnect`.
- `web/scripts/fresh.ts` (`npm run fresh`): fails on a stale generated file.
- Vector keys: values, curves, texts, session, XL3 bytes, titles, auto-map, shifts, paste, edits, snapshot, bindings, preview, messages.
- Preset keys: `presetValues`, `presetDiffers`, `presetNames`, `presetSteps`, `presetRenames`.
- `session`: a case has `bindings`, `values` and `steps`; a binding lists only cells unlike `binding()` of `tests/helpers.py`.
- A step: `input` (control, value, relative) or `drive` (control, position), optional `set` (values first), `results`, optional `pickup`.
- A result: `[target, value]` a write, `[name]` an action; writes update `values`.
- Python tests: `tests/` (`test_<topic>.py`).
- `version.py`: `VERSION`, read by the wheel build; `tools/version.py` checks `web/package.json` against it.
