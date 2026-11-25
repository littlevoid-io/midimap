# Code map

Folders and modules. Layers: [architecture.md](architecture.md).

## core/ (no TouchDesigner)

| Module | Content |
|---|---|
| `tables` | tsv rules |
| `profile` | `Control`, `parseProfile` |
| `rows` | `Row`, `parseMap`, `toCells`, `renamed`, `pinned`, `renumbered`, `withPageMoved`, `withoutPage` |
| `actions` | `ACTIONS`, `ACTION_PARS`, `HOLDS`, `STEPS`, `SHIFTED`, `isAction`, `presetName`, `layerCell`, `heldLayer`, `actionLabel` |
| `layers` | `within` (rows of one layer), `joined` (merged back), `layerCount`, `stepped` |
| `holds` | `Holds`: held holds, the active one, a pick's pause, the layer shown (`shown`) |
| `events` | `Input`, `Write`, `Action`, `Result`, `State` |
| `params`, `values` | `Param`, `Binding`; value math |
| `pages` | `bindings`, `binds` (actions on buttons only), `missing`, `layered`, `composed` (a layer over the base), `shown`, `pageNote`, `shownAfterRemoval` |
| `display` | `titleLines`: resting text of the device display; `LIVE` |
| `automap` | `Group`, `lay`, `settled`, `gathered`, `joined` |
| `edit` | `assign`, `clear`, `colored`, `grouped`, `packed`, `shifted`, `remapped` |
| `colors` | `PALETTE`, `fresh`, `tinted` |
| `defaults` | `defaults` (rows of a new map), `restored` |
| `lights` | `Light`: type, steps, index, origin of a binding |
| `pins` | `pin`, `unpinned`, `consolidated`, `displaced`, `pinnedGroups` |
| `joins` | New pars of operators with a group |
| `session` | `Session`: bindings, control positions, states, encoder sync; `input` (device), `drive` (page) |
| `presses` | `Presses`: the bindings each button press reached (`take`) |
| `drive` | What one binding does with an input: `acted`, `pressed`, `moved`, `written`, soft takeover |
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
| `ports` | `Store`, `Targets`, `Owners`, `Files`, `History`: what `core` needs of its host ([ports.md](ports.md)) |
| `memory`, `registry` | In-memory ports: `MemoryStore`, `MemoryFiles`, `MemoryHistory`; `Registry` (Targets, Owners) |
| `state` | `Rows`, base of `Mapping`: map rows (`all`), rows of the layer shown (`rows`, `merged`), auto group, `state`, `apply`, `unchanged`, `page`, `current`, `layer`, `shifted`, `pick`, `step`, `layers` |
| `mapping` | `Mapping(Rows)`: found targets (`found`), `retarget`, `moved`, `resolve`, `paged`, `poll` |
| `followed` | `Followed`: the auto group of the operator `Owners.current` returns |
| `plans` | `Plan`, `plan` (rows of the layer shown), `whole` (every row), `changed`; a plan can show a page |
| `undo` | `Undo.commit`: a plan as a `History` step; after an undo or redo the state goes to the panel while unsent |
| `texts` | Preset texts on `Files`: `parsedPreset`, `renamePreset`, `renamePresets` |

## drivers/ (no TouchDesigner)

| Module | Content |
|---|---|
| `generic` | `Generic`: any profile, set up by its `Settings` |
| `settings` | `Settings`, `parseSettings`: the driver table |
| `lcxl3` | Launch Control XL 3 |
| `support` | `Support`: what a driver supports (`SUPPORT` of each driver) |
| `catalog` | `DRIVERS` of the menu `Driver`, `SUPPORTS`, `DEFAULT`, `RELATIVE`, `FLOORS`, `lit` |

## comp/ (parts of `MapperExt`)

| Module | Content |
|---|---|
| `binder` | `Binder`, base of `MapperExt`: the parts; `Bind`, `Receive`, `Drive`, `Apply`, `Poll`, `Flush` |
| `hardware` | `Hardware`: profile, page `Controls`, `Session`, `Device`; `read`, `take`, `decode`, `show` |
| `help` | Help texts of the pars |
| `edits` | `Edits`: `assign`, `move`, `pack`, `clear`, `color`, `gather`, `loosen`, `restore` as plans |
| `groups` | `Groups`: `add`, `move`, `sort`, `remove`, `ungroup`, `color`; auto group `restart`, `resort`, `release` |
| `pages` | `Pages`: `turn`, `move`, `remove`, `act` (`page.next`, `previous`, `first`, `last`) as plans |
| `pins` | `Pins`: `bindings`, `group`; a refused pin is a plan with a `note` |
| `clipboard` | `Clipboard`: the copy in memory; `paste` as a plan with values |
| `joins` | `Joins`: new pars of operators with a group |
| `device` | `Device`: start, readiness, `reconnect`, feedback |
| `driver` | `Driver`: the driver of `Driver` or of `in_driver`; `settings`, `configure`, `relative`, `current` |
| `ports` | `Ports`: `table_device`, whether the MIDI operators opened the ports |
| `targets` | `find`, `address`, `describe`, `read`, `write`; `ParTargets`: the Targets port |
| `owners` | `NetworkOwners`: the Owners port; `offered` pars, `COMMON` |
| `store` | `ParStore`: the Store port on `table_map`, `Page`, `Pages`, `Layer`, `Preset` and the toggles |
| `tables` | `cells`, `fill` of a table DAT |
| `undo` | `UndoStack`: the History port on the undo stack of TouchDesigner |
| `writes` | `applied`: the write loop of `Apply`; returns the skipped targets. `acted`: an action's plan; a layer step has none |
| `pars` | Page `Mapper`: sections, enable expressions; page `Actions` with `Actionshead`; `PAGES` order |
| `panelpars` | Section `Panel` of page `Mapper` (`startPanel`), page `Panel`; `MODES` of `Panelmode`, `PANEL_URL` |
| `pagepars` | Pages `Map` (`buildMap`) and `Device` (`buildDevice`); `LED_PARS` |
| `controls` | Page `Controls`: one par per control, `controlPar`, `bindExpression`, `controlLayout`, `bindControls`; `laidOut` skips a rebuild |
| `files` | `FolderFiles`: the Files port on the preset folder (atomic writes); `presetFolder`, `collapse` |

## Root of the folder

- `mapper.py`: `MapperExt(Binder)`: `Load`, `Changed`, `Start`, `Reconnect`, `Relight`, `Save`.
- `Changed`: a table of `datexec_tables`; `table_map` holding the rows bound loads nothing.
- An edit writes `table_map` and binds at once: one bind per edit and per recall.
- `Apply`: the one write entry of values and actions ([values.md](values.md#write-path)).
- `Drive`: a control input from the page; `PanelExt` calls it in `perform`, in `edit` with `Paneldriveinedit`.
- `MapperExt` members: `Map`, `Edits`, `Groups`, `Pages`, `Pins`, `Presets`, `Undo`, `Clipboard`.
- `*_callbacks.py`, `*exec_*.py`, `execute_devices.py`, `execute_save.py`: callbacks of the COMP.

## panel/ (panel COMP)

| Module | Content |
|---|---|
| `panel.py` | `PanelExt`; its sockets through `Link` (`utils/weblink`) |
| `messages.py` | `Messages`: page messages (`ToHost`) applied to the mapper; `selected` |
| `access.py` | No TouchDesigner: the HTTP answer, the key check |
| `drags.py` | `Drags`: TouchDesigner items dragged over the panel and dropped |
| `mouse.py` | `Mouse`: mouse and wheel of the panel COMP for the page; `pointer` while held |
| `drops.py` | Dropped items as plans, the answer to a preview; `refusal` of a drop |
| `edits.py` | Protocol edits `act` and `update` as plans |
| `dialogs.py`, `sorts.py`, `restores.py`, `pins.py` | `openParameters`, `unsorted`, `restorable`, `unpinnable` |
| `presets.py` | Preset recall, reset, delete and file actions of the page; preset fields of `state` |
| `clipboard.py` | `copied` (the `copy` of the page), `pasted`: a paste as a plan, refused in `perform` |
| `notes.py`, `qr.py`, `rebuild.py` | Footer notes of a drop and of refusals, `qrImage`, `Rebuildpanel` |
| `share.py` | `Share`: `window_qr` of `Panelurl`, its link and copy |
| `view.py` | `View`: held frame while the size changes, looks until the live page is back ([size](panel.md#size)) |
| `size.py` | `Resize`: the page at the pixel size of the panel, paced (`Pace`, `clamp`) |
| `stall.py` | `Release`, `framed`: when the live page shows again; TouchDesigner/CEF stall workaround (repaint requests) |
| `place.py` | `Place`: `window_panel` opened at `Panelx`, `Panely`, `Panelwidth`, `Panelheight`; its place stored back |
| `panel.html`, `error.html` | The built page; the error page |

## web/src

- `state/`: `host`, `panel`, `lasso`, `preview`, `drag`, `pages`, `reorder`, `messages`, `geometry`, `names`, `keys`, `pointer`, `drive`, `layers`.
- Tab bar actions per selection and layer: `tools.ts` (`toolsOf`; vitest), `state/tools.ts`.
- Layers: `layers.ts` (layer shown, layers to show, fall-through cells; vitest), `LayerToggle` (Reka `ToggleGroup` in the header).
- Page reorder: `reorder.ts` (landing place, bar side; vitest), `state/reorder.ts` (press, drag, release).
- Indicators: `pickup.ts` (pickup, virtual knob), `touch.ts`, `state/positions`, `state/touch`.
- Geometry: `zones.ts`, `tracks.ts`, `geometry.ts`, `plate.ts`, `islands.ts`, `outline.ts`; edits of a drag: `edits.ts`.
- Lights: `lights.ts`, `arcs.ts`, `tones.ts`, `flare.ts`, `lights.css`, `cells.ts`, `overview.ts`.
- Curves: `easing.ts`, `curves.ts`. Tests: `web/tests/`.
- Curve indicator: `CurveIndicator` in `CellCurve` or on the control tab (`ControlTab`, `ControlOutline`, `ControlPart`); threshold `curveInCell`.
- `components/`: `PanelHeader`, `PageOverview` (page maps: `PageDots`), `PanelGrid`, `ControlCell` and faces, `TabBar` and parts, `PanelFooter`.
- `ModeToggle`: Reka `Switch` with a lock thumb: `edit` or `perform`.
- `PanelTooltip`: the one tooltip of the page; `IconButton` wraps a button in it.
- Symbols of the page: `SYMBOLS` in `glyphs.ts`; printed icons: `ICONS` in `icons.ts`.

## Shared and tests

- `profiles/`: device profiles. `spec/protocol.json`: messages.
- `spec/palette.json`: colors of `core/colors.py`, compared by a test.
- `spec/vectors.json`: cases shared with the web port.
- Vector keys: values, curves, texts, session, XL3 bytes, titles, auto-map, shifts, paste, edits, snapshot, bindings, preview, messages.
- Preset keys: `presetValues`, `presetDiffers`, `presetNames`, `presetSteps`, `presetRenames`.
- `session`: a case has `bindings`, `values` and `steps`; a binding lists only cells unlike `binding()` of `tests/mapper_helpers.py`.
- A step: `input` (control, value, relative) or `drive` (control, position), optional `set` (values first), `results`, optional `pickup`.
- A result: `[target, value]` a write, `[name]` an action; writes update `values`.
- Python tests: `modules/littlelib/tests/test_mapper_*.py`.
