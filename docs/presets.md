# Presets

Status: built (2026-11-22); checked in TouchDesigner. Decisions, findings, open items: [PLAN](../PLAN.md#values-state-presets).

A preset holds the manual map and its values; the surface is compared with the current preset.

## Model

- A preset is two tsv files in the folder of `Presetfolder`: `<name>.map.tsv`, `<name>.values.tsv`.
- Captured: the manual map rows and the values of their float, int, menu and toggle targets.
- Left out: pulse and momentary pars, pars driven by an expression or export.
- Left out: auto group, page shown, selection, profile, driver, surface pars.
- Current preset: one name or none (no base preset); reset and change marks use its files.
- `Presetfolder` default `presets`, relative to the project folder; empty: presets off, no note.
- Nothing is written before the first project save or preset action.

```mermaid
flowchart TD
  page[Page] --> presets[Presets]
  device[Device action] --> presets
  presets <--> files[(Preset files)]
  presets --> undo[Undo step]
  undo --> apply[Map and Apply]
```

## Actions

| Action | Effect | Enabled | Undo |
|---|---|---|---|
| Recall | Map rows, then values; the preset becomes current | Always | One step |
| New | Both files from the surface as `preset<n>`; it becomes current | Always | None |
| Save | The surface into the files of the current preset | The surface [differs](#changes-and-warnings) | None |
| Reset | Recall of the current preset | The surface differs | One step |
| Rename | Both files renamed | A current preset | None |
| Delete | Both files deleted, at once | A current preset | One step |

- Reset of a control, a selection, a group or the auto group: the values of its targets only.
- Undo of a delete writes both files back from memory; the step ends with the extension.
- Names are file stems; refused, with a footer note: empty, taken (case ignored), `\/:*?"<>|`.
- Also refused: control characters, a space or dot at the end, `next`, `previous` (actions).
- A recall replaces `table_map`; a missing file of the preset is skipped.
- Device actions: `preset.<name>` (lit while current); `preset.next`, `preset.previous` cycle by name.
- A profile `default` may name a preset action.
- Pin `preset.*` rows: a recalled map without them loses the button.

## Current preset

| After | Current preset |
|---|---|
| Recall, reset, new | The recalled or new one |
| Save | Unchanged |
| Rename of the current one | The same, under the new name |
| Delete of the current one | None until the next project save; map and values stay |
| Project save without one | New preset `default` (`preset<n>` when taken); folder created |
| Undo, redo of a recall or reset | The one before, after it |
| Project start | The stored name ([saving.md](saving.md)); files read, nothing recalled |

- A name without files in `Presetfolder` counts as none; the par keeps the name.
- The host keeps the current preset's files in memory: read at start, recall, new, save.

## Changes and warnings

- A value differs: a float by over 1e-6 of its range (`normMin`..`normMax`); others when rounded.
- Cell mark (`changed`): the first binding of the control differs; page shown only.
- A target without a preset value, or not found: no mark, never differing.
- The map differs: its rows differ from `<name>.map.tsv`; another order alone is no change.
- `differs`: a value or the map differs; refreshed by each flush, no file read.
- `Mapfile` stays the working copy of the map, written on every edit; the preset's map file is the saved copy.
- Recall warning: `missing` (par not found) or `driven` (expression, export) on each control naming it.
- The warning clears when the par can be written again, its rows change, or another recall runs.
- `note` of `state`: the last preset note, e.g. `Preset intro: skipped geo1:Tx`.
- The header shows it after the status whenever it is not empty; `status` stays the device status.

## Rules

- Values: par units, menus as index; a value text read from a file is written back unchanged.
- New value texts: whole numbers without a point, else the shortest text that reads back the same.
- Values are written through `SurfaceExt.Apply` ([values.md](values.md#write-path)).
- Auto group and page shown stay on recall; the page is limited to the last page.
- Device after recall or reset: LEDs and text update, encoders are set, faders wait for pickup.
- Reset differs from `Restore default`, which binds controls to their profile default.
- Preset actions work in `Edit` and `Perform`. The folder is listed at start and before each.
- A rename the live map follows is applied at once to every preset file ([renames.md](renames.md)).
- A project save writes the current preset's two files ([saving.md](saving.md)); tox saves write no preset.
- Without a current preset a project save creates `default` and makes it current.

## Recall order

- `Apply` writes targets of the bound map only, so a recall runs in one call (`Presets.settle`):
- 1: the values, for targets only the map before binds (an undo needs this).
- 2: `Mapping.apply` sets the rows, `SurfaceExt.Bind` binds them at once, as `retarget` does.
- 3: the values again; the targets skipped become warnings.
- The later `datexec_tables` -> `Load` -> `Bind` finds the same rows.

## Interface

- Pars: `Presetfolder` (default `presets`, relative to the project folder, as `Mapfile`); `Preset`, a menu of the names.
- A pick of `Preset` recalls; code sets it to the current preset, which a pick then ignores.
- `Presets` (`comp/presets.py`): `recall`, `reset`, `revert`, `act`, `pick` return a `Plan`; `settle` applies one.
- Its base `Library` (`comp/library.py`): `create`, `save`, `rename`, `delete`, the folder, memory.
- `Presets.marks` (`comp/marks.py`): marks, warnings, lit buttons; `Presets.retarget`: the rename pass.
- `SurfaceExt.Save`: the project save (`execute_save`).
- No TouchDesigner: `core/presets.py`, `core/marks.py`, `core/names.py`; cases in `spec/vectors.json`.
- A web-only host keeps the texts of both files in a browser store.
- Protocol: target kind `preset`; `act` with `recall`, `reset`, `add`, `save`, `remove`; `update` with `name`.
- `<name>.map.tsv`: the map format ([formats.md](formats.md#map)). `<name>.values.tsv`: [formats.md](formats.md#values).

## Page

- Decided 2026-11-22; in the look of the [screen map](screen-map.md); built 2026-11-22.
- Place: the `display` cell at the top left; the header overview keeps the page.
- Top: the name in `text-base`, else `No preset`; an accent dot while it differs.
- `text-base`: at the size of the page number `preset<n>` did not fit beside the menu and the page.
- A click on the name renames it in place, as in `GroupName.vue`: Enter or blur renames, Escape keeps.
- `expand_more` beside the name: a popover of the names (as `ColorMenu`); a pick recalls. Hover preview: not built.
- Bottom: `IconButton`s `library_add` New, `save` Save, `restart_alt` Reset, `delete` Delete; disabled ones dimmed.
- The page number moves to the top right of the cell, small: `1 / 3`.
