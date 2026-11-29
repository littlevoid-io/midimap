# Layers and actions

Layers give one control several jobs: a layer is a second set of bindings laid over the base one while it is shown. Actions are what buttons do besides setting values: turn the page, hold a layer, recall a preset, fire a pulse of your project. Together they let you run a whole set from the controller without touching the screen.

See also: [mapping](mapping.md), [presets](presets.md), [profile defaults](formats.md).

## Layers

- Layer 1 is the base. A row on a higher layer replaces the base binding of its control only.
- Controls without a row on the layer shown fall through to the base; the panel dims them.
- A Shift binding is a row that applies only while Shift Layer is held, on whatever layer that lands.
- One past the last layer is an empty layer to fill; it stays once it has a binding.
- Edits, copy and paste touch the layer shown only. A drop on a dimmed control makes a row on that layer.
- Changing the layer writes no value and is no undo step; soft takeover and LEDs follow as on a page turn.
- Pages are shared: moving or removing a page does so on every layer.

## Shown layer

- `Layer` is the current layer. A held button can show another one for as long as it is held.
- The layer shown is that of the hold pressed last and still held, else the current layer.
- `layer.shift` holds the layer above the current one; `layer.<n>` holds layer `n`.
- `layer.previous` and `layer.next` move the current layer, up to the empty one past the last.
- A pick on the panel sets the current layer and shows it at once, also while a hold is held.
- Holds, and with them Shift bindings, come back at the next press or release of a hold.

## Held buttons

- A press belongs to the binding it reached: its release goes there, also after a layer or page change.
- So a momentary button always gets its off value, even when its target left the map meanwhile.
- The binding the control has at release gets no release.
- Holds end one by one, in any order. A profile load forgets them; `Layer` stays.

## Actions

![Buttons bound to actions](screenshots/actions.png)

| Target | Effect |
|---|---|
| `page.next`, `page.previous`, `page.first`, `page.last` | Change the page |
| `layer.next`, `layer.previous`, `layer.shift`, `layer.<n>` | Step or hold a layer |
| `preset.next`, `preset.previous`, `preset.<name>` | Recall a preset; a named one is lit while current |
| `preset.new`, `preset.save`, `preset.reset` | New preset; save or reset the current one (lit while it differs) |

- An action binds on buttons only; on a fader or encoder the row binds nothing and `Unbound` lists it.
- Pin your `preset.*` buttons: a recalled map without them loses the button.
- Names and labels: [spec/actions.json](../spec/actions.json).

## Button menu

![The action menu of a button](screenshots/action-menu.png)

- Right click a button in `edit` and pick an action: it binds on every page of the layer shown.
- `With Shift` binds it as a Shift binding; `Clear` removes the binding of the layer shown.
- Below the built-in actions the menu lists the pulses your project offers (next section).

## Your own pulses as actions

- TouchDesigner: name operators in `Actionowners`; their pulses show in the button menu.
- Browser: the actions of an adapter ([browser](browser.md)).
- They behave as actions: buttons only, and Follow leaves them out.
- A source that is gone leaves its rows in the map; they show as missing.
- Any other pulse still binds by drop, anywhere; on a fader or encoder it fires when crossing the middle.

## Actions from TouchDesigner

- Page `Actions` of the midimap COMP has one pulse per built-in action: pulse it from a script or another COMP.
- A pulse from a script runs after that script, not inside it.
- Drag such a par onto a panel button to bind the action itself, independent of the COMP's path.
- Holds have no par: type `layer.shift` or `layer.<n>` as a map target or a profile default.

## Defaults

- A device profile can name default bindings per control and layer ([formats](formats.md)).
- A new or empty map gets them as normal rows on every page.
- `Restore default` brings back those of the layer shown; Shift bindings come from the map file only.
- XL3: `shift` holds the layer above, the page buttons turn pages (with Shift: first, last), the track buttons with Shift step layers.
