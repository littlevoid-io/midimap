# Preset names

Names of preset files, numbering of new and duplicated presets, list order. Presets: [presets.md](presets.md).

## Valid names

- Names are file stems: `<name>.map.tsv`, `<name>.values.tsv`.
- Refused, with a footer note: empty, taken (case ignored), `\/:*?"<>|`, control characters.
- Also refused: a space or dot at the end, `_live`, the action names.
- Action names (case ignored): `next`, `previous`, `new`, `save`, `reset`.
- A file with an action name still lists, recalls and steps; only `preset.<name>` cannot reach it.

## Numbering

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
