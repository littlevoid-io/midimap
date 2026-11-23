# Preset renames

Status: built (2026-11-22); checked in TouchDesigner (owner rename, its undo). Decisions and open items: [history](history.md#values-state-presets).

Rename pairs the live map detects are applied to every preset file in `Presetfolder`.

## Summary

- Reuses the pairs of `Mapping.retarget`; exact full-cell match in both files of every preset.
- The live state's files (`_live`) are rewritten too.
- A collision or an invalid file skips that preset; both files stay unchanged.
- Not trackable without brittle code: unheld targets, cut-and-paste moves, renames while closed.
- Those show on recall as the warning `missing`; the status line names the targets.

## Mechanism

```mermaid
flowchart TD
  rename[Rename] --> bind[Bind]
  bind --> retarget[Retarget]
  retarget --> map[Live map]
  retarget --> presets[Presets]
  presets --> core[Rename text]
  core --> files[(Preset files)]
```

- `Mapping.retarget` returns pairs with old != new; `Mapping.paged` keeps them as `Mapping.renames`.
- `SurfaceExt.Bind` calls `Presets.bound`, which passes them to `Presets.retarget`.
- Named `retarget`, not `rename`: `Library.rename(name)` renames the current preset.
- `Folder.retarget` lists the folder, reads both files of each preset fresh, writes changed ones.
- The current preset's files are read into memory again when they changed.
- Core `renamedPreset(mapText, valuesText, pairs)` returns both texts or raises `ValueError`.
- Map: `parseMap`, `rows.renamed`, `toCells` (group cells follow); values: `target` cells.
- A text without a match comes back unchanged: the file is not written.
- Collision: a new name already in the files that `pairs` does not also rename.
- Also a collision: two targets of the values file renamed to one.
- Vectors `presetRenames`: prefix and substring not matched, swap, collision, invalid file.
- Note in the status line: `Renamed 2 targets in 3 presets; skipped intro`.

## Coverage

| Case | Covered | Note |
|---|---|---|
| Owner, parent COMP or auto-group operator renamed | Yes, at once | `onNameChange`, `onPathChange` of `opexec_targets`; else the next `Flush` |
| Par renamed | Yes, late | At the next bind: page change, table change, `Reload` |
| Target only in preset files, or renamed while closed | No | No held par, no event; recall warning |
| Other pars of a renamed owner, absent live | No | Exact match only; see decisions |
| Operator moved by cut and paste or collapse | No | A new operator; the held par is invalid |
| Undo of the rename | Yes, late | No OP Execute callback on undo: the reverse pair applies at the next bind |
| Two surfaces, one folder | Same `Root` only | Second pass is idempotent; other `Root`: same text, other pars |
| File open, changed or locked | Partly | Read fresh; an unsaved editor buffer can overwrite; write error skips |
| Many presets | Yes | Only on a rename: two reads per preset, writes of changed files |
| Version control | Yes | Shown as modified; the user commits or reverts |

## Decisions

| Question | Options | Recommendation |
|---|---|---|
| When files are rewritten | At once on detection; at the next project save | At once: no pending pairs to compose or lose; same moment as `Mapfile` today |
| Collision | Skip the preset; rewrite anyway | Skip: a rewrite merges two targets into one name |
| Pars of a renamed owner absent live | Exact targets only; also `<old owner>:<any par>` | Exact only, as asked; revisit if `missing` marks pile up |
| `Root` change, opt-out | Rewrite or leave; always on or a par | Leave: every address moves, not a rename. Always on: presets cannot be turned off |

## Use case

An owner is renamed, then the rename is undone:
```mermaid
sequenceDiagram
  participant T as TouchDesigner
  participant S as Surface
  participant F as Preset files
  T->>S: name change
  S->>F: rewrite matches
  T->>S: name back
  S->>F: reverse pairs
```
