# Code map

Folders and modules. Layers: [architecture.md](architecture.md).

## core/ (no TouchDesigner)

| Module | Content |
|---|---|
| `tables` | tsv rules |
| `profile` | `Control`, `parseProfile` |
| `rows` | `Row`, `ACTIONS`, `ACTION_PARS`, `parseMap`, `toCells`, `renamed`, `pinned`, `withPage`, `withoutPage` |
| `events` | `Input`, `Write`, `Action`, `State` |
| `params`, `values` | `Param`, `Binding`; value math |
| `pages` | `bindings`, `binds` (actions on buttons only), `missing`, `layered`, `shown`, `pageNote` |
| `display` | `titleLines`: resting text of the device display; `LIVE` |
| `automap` | `Group`, `lay`, `settled`, `gathered`, `joined` |
| `edit` | `assign`, `clear`, `colored`, `grouped`, `packed`, `shifted`, `remapped` |
| `colors` | `PALETTE`, `fresh`, `tinted` |
| `defaults` | `defaults` (rows of a new map), `restored` |
| `lights` | `Light`: type, steps, index, origin of a binding |
| `pins` | `pin`, `unpinned`, `consolidated`, `displaced`, `pinnedGroups` |
| `joins` | New pars of operators with a group |
| `session` | `Session`: bindings, control positions, states, encoder sync; `input` (device), `drive` (page) |
| `drive` | What one binding does with an input: `acted`, `pressed`, `moved`, `written`, soft takeover |
| `snapshot` | `stateCells`, `snapshot`, `bindingCells`, `bound` |
| `preview` | `changes` |
| `protocol` | The messages as typed dicts |
| `owners` | `driven`: parameter targets of a target's rows, for `open` |
| `paths` | `collapsed`: a path relative to the project folder |
| `presets` | Values file: `parseValues`, `valueCells`, `formatted`, `captured`, `writes`, `renamedPreset` |
| `marks` | `differs`, `changedTargets`, `sameRows`, recall warnings (`missed`, `kept`, `warned`), `lighted` |
| `names` | Preset names: `LIVE`, `listed`, `taken`, `nameNote`, `numberedName`, `freeName`, `copyName`, `stepped` |

## drivers/ (no TouchDesigner)

| Module | Content |
|---|---|
| `generic` | `Generic`: any profile, set up by its `Settings` |
| `settings` | `Settings`, `parseSettings`: the driver table |
| `lcxl3` | Launch Control XL 3 |

## comp/ (parts of `SurfaceExt`)

| Module | Content |
|---|---|
| `binder` | `Binder`, base of `SurfaceExt`: the parts; `Bind`, `Receive`, `Drive`, `Apply`, `Poll`, `Flush` |
| `hardware` | `Hardware`: profile, page `Controls`, `Session`, `Device`; `read`, `take`, `decode`, `show` |
| `help` | Help texts of the pars |
| `rows` | `Rows`, base of `Mapping`: `table_map` rows read back after a write, auto group, `state`, `apply`, `unchanged`, `page` |
| `mapping` | `Mapping(Rows)`: target pars, `retarget`, `moved`, `resolve`, `paged`, `poll` |
| `edits` | `Edits`: `assign`, `move`, `pack`, `clear`, `color`, `gather`, `loosen`, `restore` as plans |
| `groups` | `Groups`: `add`, `move`, `sort`, `remove`, `ungroup`, `color`; auto group `restart`, `resort`, `release` |
| `plans` | `Plan`, `plan`, `changed`; a plan can show a page |
| `undo` | `Undo.commit`: a plan as an undo step |
| `pages` | `Pages`: `turn`, `add`, `remove`, `act` (also Shift's `page.first`, `page.last`) as plans |
| `pins` | `Pins`: `bindings`, `group`; a refused pin is a plan with a `note` |
| `joins` | `Joins`: new pars of operators with a group |
| `followed` | `Followed`: the auto group, `offered` pars |
| `device` | `Device`: start, readiness, `reconnect`, feedback |
| `driver` | `Driver`: the driver of `Driver` or of `in_driver`; `settings`, `configure`, `relative`, `current` |
| `ports` | `Ports`: `table_device`, whether the MIDI operators opened the ports |
| `targets` | `find`, `address`, `describe`, `read`, `write`, `bindControls`, `fill` |
| `writes` | `applied`: the write loop of `Apply`; returns the skipped targets |
| `pars` | Page `Surface`: sections, enable expressions, `MODES` of `Mode`; page `Actions` |
| `controls` | Page `Controls`: one par per control, `controlPar`, `bindExpression`, `controlLayout`; `laidOut` skips a rebuild |
| `files` | Preset files: `readPreset`, `writePreset` (atomic), `removePreset`, `movePreset`, `renamePreset`, `renamePresets` |
| `captures` | `capture`: the values of found, writable, capturable targets |
| `marks` | `Marks`: `changed` cells, `differs` (par `Marks`), `stale`, recall warnings, lit `preset.<name>` buttons |
| `folder` | `Folder`: path, listing (`scan`), `keepLive`, file writes, deleted files, `retarget` |
| `library` | `Library(Folder)`: current preset in memory, `create`, `duplicate`, `save`, `saveProject`, `rename`, `unsent` |
| `recalls` | `Recalls(Library)`: `settle` applies a preset plan; `bound` |
| `presets` | `Presets(Recalls)`: `recall`, `reset`, `revert`, `remove`, `act`, `pick` as plans |

## Root of the folder

- `surface.py`: `SurfaceExt(Binder)`: `Load`, `Changed`, `Start`, `Reconnect`, `Relight`, `Save`.
- `Changed`: a table of `datexec_tables`; `table_map` holding the rows bound loads nothing.
- An edit writes `table_map` and binds at once: one bind per edit and per recall.
- `Apply`: the one write entry of values and actions ([values.md](values.md#write-path)).
- `Drive`: a control input from the page; `ViewExt` calls it in `perform`, in `edit` with `Editdrive`.
- `SurfaceExt` members: `Map`, `Edits`, `Groups`, `Pages`, `Pins`, `Presets`, `Undo`.
- `*_callbacks.py`, `*exec_*.py`, `execute_devices.py`, `execute_save.py`: callbacks of the COMP.

## view/ (screen map COMP)

| Module | Content |
|---|---|
| `view.py` | `ViewExt` |
| `messages.py` | `Messages`: page messages (`ToHost`) applied to the surface; `selected` |
| `clients.py` | The connected pages |
| `access.py` | No TouchDesigner: the HTTP answer, the key check |
| `drags.py` | `Drags`: TouchDesigner items dragged over the panel and dropped |
| `panel.py` | `Panel`: mouse and wheel of the panel for the page; `pointer` while held |
| `drops.py` | Dropped items as plans, the answer to a preview; `refusal` of a drop |
| `edits.py` | Protocol edits `act` and `update` as plans |
| `panels.py`, `sorts.py`, `restores.py`, `pins.py` | `openParameters`, `unsorted`, `restorable`, `unpinnable` |
| `presets.py` | Preset recall, reset, delete and file actions of the page; preset fields of `state` |
| `notes.py`, `qr.py`, `rebuild.py` | Footer notes of a drop and of refusals, `qrImage`, `Maprebuild` |
| `share.py` | `Share`: `window_qr` of `Mapurl`, its link and copy |
| `view.html`, `error.html` | The built page; the error page |

## web/src

- `state/`: `host`, `map`, `lasso`, `preview`, `drag`, `pages`, `messages`, `geometry`, `names`, `keys`, `pointer`, `drive`.
- Indicators: `pickup.ts` (pickup, virtual knob), `touch.ts`, `state/positions`, `state/touch`.
- Geometry: `zones.ts`, `tracks.ts`, `geometry.ts`, `plate.ts`, `outline.ts`; edits of a drag: `edits.ts`.
- Lights: `lights.ts`, `arcs.ts`, `tones.ts`, `flare.ts`, `lights.css`, `cells.ts`, `overview.ts`.
- Curves: `easing.ts`, `curves.ts`. Tests: `web/tests/`.
- `components/`: `MapHeader`, `PageOverview`, `MapGrid`, `ControlCell` and faces, `TabBar` and parts, `MapFooter`.
- `ModeToggle`: Reka `ToggleGroup` of the modes, items are `IconButton`s.
- `MapTooltip`: the one tooltip of the page; `IconButton` wraps a button in it.
- Symbols of the page: `SYMBOLS` in `glyphs.ts`; printed icons: `ICONS` in `icons.ts`.

## Shared and tests

- `profiles/`: device profiles. `spec/protocol.json`: messages.
- `spec/palette.json`: colors of `core/colors.py`, compared by a test.
- `spec/vectors.json`: cases shared with the web port.
- Vector keys: values, curves, texts, session, XL3 bytes, titles, auto-map, shifts, edits, snapshot, bindings, preview, messages.
- Preset keys: `presetValues`, `presetDiffers`, `presetNames`, `presetSteps`, `presetRenames`.
- `session`: a case has `bindings`, `values` and `steps`; a binding lists only cells unlike `binding()` of `tests/surface_helpers.py`.
- A step: `input` (control, value, relative) or `drive` (control, position), optional `set` (values first), `results`, optional `pickup`.
- A result: `[target, value]` a write, `[name]` an action; writes update `values`.
- Python tests: `modules/littlelib/tests/test_surface_*.py`.
