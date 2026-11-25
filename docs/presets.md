# Presets

A preset holds the manual map and its values, recalled on demand. The live state is free editing without a preset.

## Model

- A preset is two tsv files in the folder of `Presetfolder`: `<name>.map.tsv`, `<name>.values.tsv`.
- A stem lists as a preset only while both files exist.
- A stem with one file is no preset; its name still counts as taken.
- Captured: the manual map rows and the values of their float, int, menu and toggle targets.
- Left out: pulse and momentary pars, pars driven by an expression or export.
- Left out: auto group, page shown, selection, profile, driver, mapper pars.
- Current: one named preset, or the live state (`Preset` empty).
- `Presetfolder` default `presets`, relative to the project folder; empty: the project folder.
- Presets are always on.

## Live state

- One live state beside the named presets; label `Live` on the page and in the `Preset` menu.
- Files: `_live.map.tsv`, `_live.values.tsv` in the preset folder; the stem is reserved.
- `_working.map.tsv` (`Mapfile`) is the map in use, written on every edit: the file to edit by hand.
- Every other file is a stored state: an edit of it shows only after a recall.
- Live state current: no change marks, `differs` false; Save, Reset, Rename and Delete do nothing.
- Its files are written when the mapper leaves it for a named preset: recall, redo, New.
- Also written by a project save while it is current.
- While a named preset is current its files stay untouched.
- So it always holds the mapper as it was last edited freely.
- A recall of it (`Live` in the list, `Preset` empty or `_live`): one undo step, as any recall.
- A missing live file is skipped: map or values stay.

```mermaid
flowchart TD
  live[Live state] -->|recall, New| named[Named preset]
  named -->|recall Live, delete| live
  named -->|recall| named
  live --> files[(_live files)]
```

## Actions

| Action | Effect | Undo |
|---|---|---|
| Recall | Map rows, then values; the preset becomes current | One step |
| New | Both files from the mapper as `preset01`, `preset02`, ...; it becomes current | None |
| Duplicate | Copies both files under the next free number ([naming](#naming)); current unchanged | None |
| Save | The mapper into the files of the current preset | None |
| Reset | Recall of the current preset | One step |
| Rename | Both files of the current preset renamed | None |
| Delete | Both files deleted at once | One step |

- Duplicate of the live state is New: a preset from the mapper, which becomes current.
- Delete of the current preset recalls the live state in the same undo step.
- Undo of that delete writes both files back; the preset is current again.
- Delete of another preset changes nothing live; undo writes its files back.
- Reset of a control, a selection, a group or the auto group: the values of its targets only.
- Names are file stems; refused, with a footer note: empty, taken (case ignored), `\/:*?"<>|`.
- Also refused: control characters, a space or dot at the end, `_live`, the action names.
- Action names (case ignored): `next`, `previous`, `new`, `save`, `reset`.
- A file with an action name still lists, recalls and steps; only `preset.<name>` cannot reach it.
- A recall replaces `table_map`; a file gone since the listing is skipped.
- A target only the map before binds keeps its value on a recall.
- Device actions: `preset.<name>` (lit while current); `preset.next`, `preset.previous` cycle the named presets.
- From the live state `preset.next` recalls the first preset by name, `preset.previous` the last.
- `preset.new`: New. `preset.save`: Save. `preset.reset`: Reset. Save and Reset do nothing in Live.
- `preset.save`, `preset.reset` buttons are lit while the mapper differs (`differs`; off with `Changemarks` off).
- Same actions as pulses on page `Actions` ([component.md](component.md#actions)).
- A profile `default` may name a preset action. Pin `preset.*` rows: a recalled map without them loses the button.

## Naming

- Numeric suffix: the trailing ASCII digits of a name; its width counts leading zeros.
- Duplicate of a numbered name: the next free number above the source's.
- That number keeps at least the source's width; it grows past it (`99`, `100`).
- Duplicate of a name without a suffix: `<name> 02` (the source is the first), then the next free.
- New: the first free `preset01`, `preset02`, ...; width 2.
- Free: no stem of a preset file in the folder equal to it, case ignored.
- Lower free numbers are not reused: a duplicate always counts up from its source.
- A name of digits only is all suffix: `07` gives `08`.
- Numbers of any length count exactly (Python `int`, `BigInt` in the web fixture).
- Unpadded names such as `preset1` stay as they are and only count as taken.
- Order of the list, the `Preset` menu and `preset.next`: plain characters, case ignored.
- No natural sort: zero padding keeps numbered names in numeric order.
- Rules: `core/names.py` (`numberedName`, `freeName`, `copyName`); cases in `spec/vectors/presetNames.json`.

| Source | Folder also holds | Duplicate |
|---|---|---|
| `intro` | | `intro 02` |
| `intro` | `intro 02`, `intro 03` | `intro 04` |
| `intro 02` | `intro 03` | `intro 04` |
| `take09` | | `take10` |
| `take9` | | `take10` |
| `a007` | | `a008` |
| `v99` | | `v100` |
| `mix 2.5` | | `mix 2.6` |
| Live state (New) | `preset01`, `preset1` | `preset02` |

## Current preset

| After | Current |
|---|---|
| Recall, reset, New | The recalled or new one |
| Recall of Live, delete of the current one | The live state |
| Save, duplicate, delete of another | Unchanged |
| Rename of the current one | The same, under the new name |
| Undo, redo of a recall, reset or delete | The one before, after it |
| Project save | Unchanged: no preset is created |
| Project start | The stored `Preset`; empty or without both files: the live state; nothing recalled |

- The host keeps the current preset's files in memory: read at start, recall, new, save.

## Changes and warnings

- A value differs: a float by over 1e-6 of its range (`normMin`..`normMax`); others when rounded.
- Cell mark (`changed`): the first binding of the control differs; page shown only.
- The map differs: its rows differ from `<name>.map.tsv`; another order alone is no change.
- `differs`: a value of any page or the map differs; refreshed by each flush, no file read.
- A flush follows the controls of the page shown.
- The poll flushes when a target of another page changed its mark (`Marks.stale`).
- Without the poll, an edit of a target only on another page waits for the next flush.
- Device input, page drive, poll, undo and redo send `state` when its preset fields changed (`Library.unsent`).
- `Changemarks` off (`Change Marks`): no `changed`, `differs` false; recall warnings still show.
- Recall warning: `missing` (par not found) or `driven` (expression, export) on each control naming it.
- The warning clears when the par can be written again, its rows change, or another recall runs.
- `note` of `state`: the last preset note, e.g. `Preset intro: skipped geo1:Tx`.

## Rules

- Values: par units, menus as index; a value text read from a file is written back unchanged.
- New value texts: whole numbers without a point, else the shortest text that reads back the same.
- Values are written through `MapperExt.Apply` ([values.md](values.md#write-path)).
- Auto group and page shown stay on recall; the page is limited to the last page.
- The clipboard stays on recall: copy in one preset, paste in another ([mapping](mapping.md#copy-and-paste)).
- Preset actions work in `Edit` and `Perform`.
- The folder is listed at start, before each preset action and for each `state` (`Folder.scan`).
- Start (also a `Presetfolder` change) clears the note.
- A rename the live map follows is applied to every preset file and the live state ([renames.md](renames.md)).
- Project save: [saving.md](saving.md); tox saves write no preset.
- Empty `Presetfolder`: project files `<x>.map.tsv` and `<x>.values.tsv` list as a preset `<x>`.

## Recall order

- `Apply` writes targets of the bound map only, so a recall runs in one call (`Presets.settle`):
- 0: leaving the live state for a named preset writes the live files first.
- 1: the values, for targets only the map before binds (an undo needs this).
- 2: `Mapping.apply` sets the rows, `MapperExt.Bind` binds them at once.
- 3: the values again; the targets skipped become warnings.
- A delete plan (`Plan.removed`) deletes or writes back the files before step 0.

## Interface

- Pars: `Presetfolder` (page `Mapper`); `Preset`, `Changemarks` (page `Map`).
- `Preset` menu: `_live` labelled `Live (no preset)`, then the names.
- `Presets` (`core/presetplans.py`): `recall`, `reset`, `revert`, `remove`, `act`, `pick` return a `Plan`.
- `Recalls` (`core/recalls.py`): `settle` applies one; `bound` follows a bind.
- `Library` (`core/library.py`): current preset, `create`, `duplicate`, `save`, `saveProject`, `rename`.
- `Library.shown`, `sent`, `unsent`: the preset fields of `state`, as last sent.
- `Folder` (`core/folder.py`): path, listing (`scan`: `names`, `taken`), `keepLive`, file writes, `retarget`.
- No TouchDesigner: `core/presets.py`, `core/marks.py`, `core/names.py`; cases in `spec/vectors/preset*.json`.
- Protocol: `state` carries `presets` and `preset` (empty: live); `act` `recall`, `reset`, `add`, `save`, `remove`.
- Files: [formats.md](formats.md#map), [formats.md](formats.md#values).

## Page

- The `display` cell: the name as a control label (`text-label`), else `Live` with its icon.
- An accent dot at the top right while it differs.
- A click on the name renames it in place: Enter or blur renames, Escape keeps.
- `expand_more`: the list, `Live` first, then the names; a pick recalls.
- List rows: duplicate and delete on hover or focus; the `Live` row duplicates into a new preset.
- Top line, right: Save and Reset; disabled ones dimmed. Bottom line: `Page 1 / 3`. Layout: [panel.md](panel.md#presets).
