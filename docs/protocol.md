# Protocol

Messages between the panel page and its host. Server and link in TouchDesigner: [panel-host.md](panel-host.md).

## Schema

- [spec/protocol.json](../spec/protocol.json) (JSON Schema, draft 2020-12) defines every message.
- `core/protocol.py` holds the same shapes as typed dicts; a test compares the two.
- The page generates its types from the schema (`src/protocol.ts`).
- Examples: [spec/vectors/messages.json](../spec/vectors/messages.json).
- A new action is a value of `action`, a new property a key of `properties`.
- `protocolVersion` of the schema root: the version of the messages; a change of a message shape raises it.
- `spec/generate.py` writes it to `core/spec.py` (`PROTOCOL_VERSION`); the page imports it from the schema.

## Version

- Each connect: the host sends `welcome` with its `protocolVersion`, then `bindings` and `state` (`Tells.publish`).
- The page applies no other message before a `welcome` of its own version.
- Another version: an error; the page shows only the mismatch, drops the state it had and sends nothing.
- A closed connection waits for the next `welcome`. No compatibility between versions.

## To the page

| Message | Content |
|---|---|
| `welcome` | The host's `protocolVersion`; first on each connect |
| `state` | The page shown, with values, the selection, the status, the device, `mode`, `editDrive`, `positions`, `exposed`, `draft`, `presets`, `preset`, `differs`, `note`, `layer`, `layers`, `actions`, `shifts` |
| `bindings` | Every page, without values; `unsorted`, `restorable`, `unpinnable` |
| `hover`, `leave` | A TouchDesigner drag is over a point, or gone |
| `locate` | Which control is at this point: a drop |
| `changes` | Answer to a preview, with a `note` for the footer; `refused`: the edit changes nothing |
| `keys` | Ctrl and Shift held over the panel; to the panel's page only ([input](panel-host.md#input)) |
| `pointer` | The cursor of a held drag, also beyond the panel; to the panel's page only |
| `building` | `Rebuildpanel` runs |

- A refused edit (`drops.refusal`): `changes` with `refused`; a refused drag of pars: `hover` with `insert` false.
- `unsorted`: groups a sort would change (`core/hints.py`).
- `restorable`: controls a restore would change, from `Edits.restore` plans (`core/hints.py`).
- `unpinnable`: groups of the map whose pin does not fit, from `Pins.group` plans (`core/hints.py`).
- `pinned` of a control in `state` marks a pinned binding.
- `changed`, `warning` of a control in `state`: preset marks of the page shown.
- `state` and `bindings`: at most once each per host frame, at its end (`core/tells.py`).
- `state` is sent when its content changed, or after an event that asks for it (below).
- `bindings` is sent when the bindings table changed.
- `state` carries what changes with values, a recall or a par of `midimap`.
- `presets`: the named presets, sorted; with every `state`, so the list never lags the current preset.
- The preset folder is listed again for each `state`.
- `preset` empty: the live state; the page shows it as `Live`.
- `status`: the device status, or a table note, with the note of another host ([device](device.md#another-host)).
- `note`: the last preset note (empty: none).
- The host sends `state` after each preset file action and after a project save.
- Also after device input, a page `drive` or a poll that changed `presets`, `preset`, `differs` or `note`.
- `exposed`: `Panelnetworkaccess` on and `Panelkeyrequired` off; the page header shows a warning. Browser host: false.
- `mode`, `editDrive`, `positions`: pars `Panelmode`, `Paneldriveinedit`, `Panelhardwarepositions`. Preset fields: `core/presetrequests.py`.
- `draft`: the page shown is past the last page with rows; pinned rows do not count.
- `layer`: the layer shown, from 1: the active hold's, else `Layer` (the current layer); `layers`: the layer count.
- `layer` of a control: the layer of its binding, 0 a Shift binding; a layer 1 or Shift binding on another layer falls through.
- `actions`: what a button's menu offers, `{target, label, source}` ([mapping](actions.md#button-menu)).

## From the page

| Message | Content |
|---|---|
| `select` | Names every selected control |
| `page` | Any `step`; the overview jumps |
| `hit` | Answer to `locate` |
| `preview` | What an edit would change; or `drop` for dragged items |
| `open` | Parameter dialogs of a target's operators; not an edit |
| `act` | An action on a target |
| `update` | Properties of the rows of a target; the name of a preset |
| `drive` | A control input: `value` a position 0..1; a button 1 pressed, 0 released |
| `switch` | Sets the mode of midimap: `edit` or `perform` |
| `layer` | A pick: sets `Layer` of the midimap COMP (from 1 to one past `layers`), pauses holds until the next hold event |

- `act` actions: `move`, `remove`, `sort`, `keep`, `group`, `ungroup`, `add`, `restore`, `recall`, `reset`, `save`, `copy`, `paste`.
- `copy` of a control or the selection: the host keeps rows and values; no edit, never previewed.
- `paste` of the selection: from its first control, or in place without one ([mapping](mapping.md#copy-and-paste)).
- A paste by key: the page sends a `preview` first, for its refusal note only, then the `act`.
- `keep` saves the auto group; `remove` of a page: any page.
- `move` of a page: to the place `page` of `act` (its new number); `page` is 0 for other actions.
- A page move needs both numbers on pages with rows; the draft does not move.
- No page `add`: `+` sends `page` with the step to the draft.
- Preset `add`: a copy under the next free number ([names](presets.md#names)); of `name` empty (live state): a new preset from midimap.
- Preset `remove`: deletes `name`, one undo step; the current one returns to the live state.
- Preset `recall` of `name` empty: the live state.
- `reset` of the preset: map and values; of a control, selection, group or auto group: values only.
- `update` properties: `color`, `group` (new name), `pin`, `curve`, `name` (new preset name), `action` with `shift`.
- `action` on a `control`: binds it on every page of the layer shown (`shift`: of the Shift layer; `""` removes); previewable; refusals as a drop.
- `pin` true pins; false moves rows onto the page shown.
- `switch` sets `Panelmode` and sends `state`; `drive` reaches `Host.drive` in `perform`, in `edit` only with `Paneldriveinedit` on.

## Targets

| Kind | Name |
|---|---|
| `control` | The binding of that control |
| `selection` | The selected controls' bindings; the host holds the selection |
| `group` | A group of the map |
| `auto` | The auto group |
| `page` | The page numbered `name` |
| `preset` | The preset `name` (empty: the live state); `reset`, `save`, `update`: the current one |

- A target without the action does nothing.

## Link

- Pages connect with the web link first: `link.hello`, `link.welcome`, then these messages.
- Link messages (`link.*`) are not in `spec/protocol.json`; the key never appears in them ([weblink](../src/midimap/td/weblink/README.md)).
- A welcomed page makes the host send `bindings` and `state` to every page (`Tells.publish`).
- The browser host passes the same messages through `WorkerTransport` without a link.
