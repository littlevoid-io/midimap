# Presets

A preset is a snapshot of your map together with the values of everything it controls: recall it and the controller and the parameters are back where you saved them. Each preset is two small text files, so presets diff and merge in version control. Without a preset you work in the live state, which is saved the same way and never asks to be named.

See also: [preset actions on buttons](layers.md), [file formats](formats.md).

![Presets](screenshots/presets.png)

## What you can do

- Save looks or scenes and step through them from the controller (`preset.next`, `preset.<name>`).
- Try things out, then Reset: the whole preset, one group, or one control (double click).
- See what you changed: an accent dot marks every control that differs from the preset.

## How it works

- A preset is `<name>.map.tsv` and `<name>.values.tsv` in `Presetfolder`; in the browser, in the page store ([browser](browser.md)).
- It captures the map rows and the values of their float, int, menu and toggle targets.
- Not captured: pulses, momentary pars, driven pars, the auto group of Follow, the page shown.
- The map in use is `Mapfile`, written on every edit. Preset files change only when you save.
- The live state uses the stem `_live`. It is written when a named preset takes over, and on project save.
- A project save writes the current preset or the live state; in the browser the app calls `midimap.save()`.
- At project start the stored preset is current again; nothing is recalled.

## Gotchas

- Recall, Reset and Delete are undo steps; New, Save, Duplicate and Rename are not.
- A preset lists only while both of its files exist.
- A refused name says why in the footer; `_live` and the action names (`next`, `save`, ...) are reserved.
- The list and `preset.next` sort by plain characters: `take10` comes before `take9`.
- After a recall, a control can warn `missing` (par not found) or `driven` (expression or export).
- `Changemarks` off hides the dots; recall warnings still show.
- Naming cases: [spec/vectors/presetNames.json](../spec/vectors/presetNames.json).

## Target renames

- Rename an operator or a par your live map uses, and every preset file is renamed with it.
- Operator renames apply at once; par renames at the next bind (page change, `Reload`).
- A preset where the new name collides is skipped and left unchanged; the status line names it.
- Not followed: targets that are only in preset files, renames while the project is closed, operators moved by cut and paste, a `Root` change.
- Those show as `missing` on recall.

## Recall order

Values can only be written to targets the bound map knows, so a recall runs in one call (`Presets.settle`):

1. Leaving the live state for a named preset writes the live files.
2. The values are written for targets only the outgoing map binds (an undo needs this).
3. The new rows are set and bound.
4. The values are written again; targets that could not be written become warnings.
