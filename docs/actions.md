# Actions

Targets that run a function instead of setting a value: built-in actions and flagged pulses, bound to buttons.

## Built-in actions

Buttons `b4`, `b6` bound to actions, `b5` to a flagged pulse of `strobe1`, beside parameters:

![Buttons bound to actions](screenshots/actions.png)

| Target | Effect | Default label |
|---|---|---|
| `page.next`, `page.previous`, `page.first`, `page.last` | Change the page | `Next page`, ... |
| `layer.next`, `layer.previous` | Step the current layer | `Next layer`, `Previous layer` |
| `layer.shift` | Shift Layer: holds the layer above the current one while pressed | `Shift Layer` |
| `layer.<n>` | Holds layer `n` (from 1) while pressed | `Hold layer <n>` |
| `preset.next`, `preset.previous` | Cycle the named presets, by name | `Next preset`, ... |
| `preset.new`, `preset.save`, `preset.reset` | New preset; save or reset the current one | `New preset`, ... |
| `preset.<name>` | Recall that preset; lit while current | `<name>` |

- Names, labels, order: `actions`, `holds`, `steps` of `spec/actions.json` (`core/actions.py`).
- An action binds on a button only; a press runs it.
- An action row on an encoder or fader binds nothing; `Unbound` lists its target.
- No action adds or removes a page: `page.add`, `page.remove` are parse errors.
- `preset.<next, previous, new, save, reset>` are actions: a preset with such a name cannot be bound.
- Layer actions: [layers.md](layers.md); preset actions: [presets.md](presets.md#actions).
- A pulse fired and a built-in action run flash their button ([feedback](feedback.md#pulse-lights)); a hold stays lit while held.

## Button menu

The menu of a button (right click): built-in actions by source, the flagged pulses of `strobe1` under its name:

![The action menu of a button](screenshots/action-menu.png)

- A button's menu (right click in `edit`) binds an action: `update` with `action` (`core/menu.py`).
- Sections: `Pages`, `Layers` (steps, Shift Layer, `Hold layer <n>`), `Presets`, then one per source.
- A pick binds every page of the layer shown, in place of that control's rows there; one undo step.
- `With Shift`: the same on the Shift layer; its `Clear` removes the Shift row, disabled without one.
- `Clear`: `remove` of the binding of the layer shown.
- Encoders and faders: one disabled item, `Actions can only be assigned to buttons`; a pinned button: `Pinned: unpin to change`.
- An item shows the action's label; its tooltip the action's name (`target` after the last `:`).
- The action of the button on the layer shown is checked, with its source.
- The Shift action (`state.shifts`: the control's every-page row of the Shift layer) is checked in `With Shift`.

## Flagged pulses

- A host flags pulses of a source as actions (`Param.action`): target `<owner>:<name>`.
- Listed by `Owners.actions`; they sit on a button's menu under their source.
- TouchDesigner: the pulses of the operators in `Actionowners` (page `Actions`); source: the operator name.
- A COMP lists its custom pulses; any other operator its built-in pulses too (`actionPar`).
- Browser: `Adapter.actions`; source: the action's `group` ([adapters](adapters.md#contract)).
- They bind to buttons only; on an encoder or fader they bind nothing (`pages.binds`).
- A drop of one on an encoder or fader is refused: `Actions can only be assigned to buttons`.
- A dropped operator lays its flagged pulses on buttons, as any pulse.
- Follow leaves them out: it maps content, not functions.
- A source gone: its rows stay and show as missing (`Unbound`).
- Unflagged pulses keep the rule of encoders and faders: crossing 0.5 fires.

## Page Actions

TouchDesigner page `Actions`: header `Actionshead` (`Drag onto a panel button to map`), one pulse per action, then `Actionowners`.

| Par | Action |
|---|---|
| `Pagenext`, `Pageprevious`, `Pagefirst`, `Pagelast` | `page.next`, `page.previous`, `page.first`, `page.last` |
| `Layerprevious`, `Layernext` | `layer.previous`, `layer.next` |
| `Presetnext`, `Presetprevious`, `Presetnew`, `Presetsave`, `Presetreset` | `preset.next`, `preset.previous`, `preset.new`, `preset.save`, `preset.reset` |
| `Actionowners` | OP list: operators whose pulses are actions |

- Par names come from the action id (`Presetnext` for `preset.next`): `ACTION_PARS`; `Build` adds the page.
- Holds (`layer.shift`, `layer.<n>`) have no par: type them as a map target or set them as a profile default.
- A pulse runs the action through `Host.act`, as a device button: same undo steps.
- A pulse from a script runs its action after that script, not inside it.
- After a pulse the state goes to the panel only when it changed.
- A drop of one of these pars on a button binds its action (`preset.next`), not the par.
- So the map stays portable: an action target does not depend on where the midimap COMP sits.
- A drop with several pars binds only the actions among them; other midimap pars are refused.
- Refusal for other midimap pars: footer `Only the Actions pars of midimap bind`.
