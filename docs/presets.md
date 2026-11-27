# Presets

A preset holds the manual map and its values, recalled on demand; the live state is free editing without one. Names: [preset-names.md](preset-names.md). Panel: [panel.md](panel.md#preset-cell).

## Model

- A preset is two tsv files in the folder of `Presetfolder`: `<name>.map.tsv`, `<name>.values.tsv`.
- A stem lists as a preset only while both files exist; a stem with one file still counts as taken.
- Captured: the manual map rows and the values of their float, int, menu and toggle targets.
- Left out: pulse and momentary pars, driven pars, auto group, page shown, selection, profile, driver, midimap pars.
- Current: one named preset, or the live state (`Preset` empty).
- `Presetfolder` default `presets`, relative to the project folder; empty: the project folder.
- Browser host: the files live in the page store ([browser](browser.md#store)). Presets are always on.

## Live state

- One live state beside the named presets; label `Live` on the page and in the `Preset` menu.
- Files: `_live.map.tsv`, `_live.values.tsv` in the preset folder; the stem is reserved.
- `_working.map.tsv` (`Mapfile`) is the map in use, written on every edit; other files show edits only after a recall.
- Live state current: no change marks, `differs` false; Save, Reset, Rename and Delete do nothing.
- Its files are written when midimap leaves it for a named preset (recall, redo, New) and by a project save while current.
- While a named preset is current its files stay untouched.
- A recall of it (`Live` in the list, `Preset` empty or `_live`): one undo step, as any recall.
- A missing live file is skipped: map or values stay.

```mermaid
flowchart TD
  live[Live state] -->|recall, New| named[Named preset]
  named -->|recall Live, delete| live
  named -->|recall| named
  live --> files[(Live files)]
```

## Actions

| Action | Effect | Undo |
|---|---|---|
| Recall | Map rows, then values; the preset becomes current | One step |
| New | Both files from midimap as `preset01`, `preset02`, ...; it becomes current | None |
| Duplicate | Copies both files under the next free number ([naming](preset-names.md)); current unchanged | None |
| Save | The map and values into the files of the current preset | None |
| Reset | Recall of the current preset | One step |
| Rename | Both files of the current preset renamed | None |
| Delete | Both files deleted at once | One step |

- Duplicate of the live state is New: a preset from midimap, which becomes current.
- Delete of the current preset recalls the live state in the same undo step; undo writes both files back.
- Delete of another preset changes nothing live; undo writes its files back.
- Reset of a control, a selection, a group or the auto group: the values of its targets only.
- A recall replaces `table_map`; a file gone since the listing is skipped.
- A target only the map before binds keeps its value on a recall.
- Device actions ([actions](actions.md)): from the live state `preset.next` recalls the first preset, `preset.previous` the last.
- `preset.save`, `preset.reset` buttons are lit while midimap differs (`differs`; off with `Changemarks` off).
- A profile `default` may name a preset action. Pin `preset.*` rows: a recalled map without them loses the button.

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
- The poll flushes when a target of another page changed its mark (`Marks.stale`); without it, the next flush shows it.
- Device input, page drive, poll, undo and redo send `state` when its preset fields changed (`Library.unsent`).
- `Changemarks` off (`Change Marks`): no `changed`, `differs` false; recall warnings still show.
- Recall warning: `missing` (par not found) or `driven` (expression, export) on each control naming it.
- The warning clears when the par can be written again, its rows change, or another recall runs.
- `note` of `state`: the last preset note, e.g. `Preset intro: skipped geo1:Tx`; shown after the status.

## Rules

- Files: [formats](formats.md#values). Values are written through `Host.apply` ([values](values.md#write-path)).
- Auto group and page shown stay on recall; the page is limited to the last page.
- The clipboard stays on recall: copy in one preset, paste in another ([mapping](mapping.md#copy-and-paste)).
- Preset actions work in `Edit` and `Perform`.
- The folder is listed at start, before each preset action and for each `state` (`Folder.scan`).
- A rename the live map follows is applied to every preset file and the live state ([renames.md](renames.md)).
- Project save writes the current preset or the live state ([saving](saving.md#project-save)); browser: `midimap.save()`.
- Empty `Presetfolder`: project files `<x>.map.tsv` and `<x>.values.tsv` list as a preset `<x>`.

## Recall order

- `Host.apply` writes targets of the bound map only, so a recall runs in one call (`Presets.settle`):
- 0: leaving the live state for a named preset writes the live files first.
- 1: the values, for targets only the map before binds (an undo needs this).
- 2: `Mapping.apply` sets the rows, `Host.bind` binds them at once.
- 3: the values again; the targets skipped become warnings.
- A delete plan (`Plan.removed`) deletes or writes back the files before step 0.
