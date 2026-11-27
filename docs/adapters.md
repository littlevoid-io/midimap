# Adapters

How the browser host reaches the params of a web app: the adapter contract, drags onto the panel, and the shipped adapters. Host: [browser.md](browser.md).

## Contract

```ts
type Style = 'float' | 'int' | 'toggle' | 'momentary' | 'pulse' | 'menu'
interface Param { id: string; label: string; style: Style; low?: number; high?: number; options?: string[]; group?: string }
type Action = Pick<Param, 'id' | 'label' | 'group'> // a function of the panel; group: its source on the menu
type Change = { kind: 'values'; targets: string[] } | { kind: 'params' } | { kind: 'active' }
interface Adapter {
  params(): Param[]                                  // panel order
  actions?(): Action[]                               // write(id, 1) runs one; read(id) is 0
  read(target: string): number
  write(target: string, value: number): void
  watch(changed: (change: Change) => void): () => void
  active(): string | null                            // the owner Follow maps
  open?(owner: string): void                         // shows the folder of owner
}
```

- Target `<owner>:<name>`; owner `<panel>` or `<panel>/<folder>`, folders joined by `/`.
- `midimap.add(adapter)` returns its removal; two params with one `id` throw.
- Shipped: `ObjectAdapter` (a plain object), `lilGuiAdapter(gui, name?)`, `tweakpaneAdapter(pane, name?)`, `dialkitAdapter(panel)`.
- Actions go to the host as flagged pulses: on a button's menu, buttons only, not followed ([actions](actions.md#flagged-pulses)).
- Assigning: drag a row or folder onto the panel; Follow on `active()`; `midimap.bind(targets, control)`.
- A press or focus in a folder makes it the active owner; so does a press on its handle.

## Drags

- Hover a param row or folder header: a drag tab shows at its edge; with Alt, the whole row drags.
- Overlay: one `<midimap-drag>` per adapter in `<body>` (`overlay.ts`), in a shadow root with the panel tokens.
- Marks: attribute `data-midimap-drag` (`grab`, `ghost`) on the library element; a sheet adopted by the document.
- The tab stays while the cursor travels from the row to it, and while a mouse button is held.
- Tab: outside the left edge; past the viewport, outside the right edge; else inside the left edge.
- Outline: cut to where the element shows; hidden when too little shows.
- A press on the tab starts the HTML drag (`startDrag`); the library never sees it.
- Ghost: the element with the outline (`setDragImage`), held at the grab point.
- A param row carries its target; it binds as a single row, no group.
- A folder (also the root) carries its owner and every folder below with params, in panel order.
- Each owner maps as a group of its own, as operators dropped at once in TouchDesigner.
- Groups lay out from the control hit on; each skips controls taken before; overflow goes to later pages.
- Follow maps the active owner, then every folder below with params, as one auto group.
- A folder without params in it or below shows no tab.
- Drop zone: the element of `mountPanel` (`WorkerTransport.mount`, `zone.ts`).
- Own rows: `startDrag(event, targets, owners)`, `endDrag()`, `dragged()` ([package](package.md#entries)).
- Own drop zones: `midimap.drag(items)`, `point`, `drop(items, u, v)`; `items` is `Dragged`.

## Button presses

- A press on a pulse row (lil-gui function, Tweakpane button, DialKit action) holds it until release or blur.
- While held, the adapter reads the pulse as 1 (`Tracker.hold`): a button bound to it lights.
- A press with Alt drags; it holds nothing.

## little-dialkit

- Panel controls on the root owner `<id>`: `<id>:version.<key>` (`dialkit/versions.ts`), source `Versions`.

| Key | Kind | Does |
|---|---|---|
| `active` | menu over `versions.entries` (base first) | Selects the version |
| `save`, `saveAs` | action | Saves the edits into the version; as a new version |
| `reset` | action | Discards the edits, after asking |
| `previous`, `next` | action | The version before or after, wrapping (keys `[`, `]`) |

- `dialkitAdapter(panel, { unsaved })`: edits when midimap switches or resets the version.

| `unsaved` | `active`, `previous`, `next` | `reset` |
|---|---|---|
| `discard` (default) | `versions.discard()`, then the switch: no prompt | `versions.discard()`: no prompt |
| `save` | `actions.save()`, then the switch | `actions.reset()`: asks |
| `confirm` | `versions.select`: the panel's prompt | `actions.reset()`: asks |

- A new, removed or renamed version is a `params` change.
- The action buttons are found by their `title`: not part of little-dialkit's API (0.2.0).

## Tweakpane

- Checked against Tweakpane 4.0.5; `@tweakpane/core` 2.0.5 for its types only.
- Params: sliders `float` (`int` on a whole step), lists `menu`, booleans `toggle`, buttons `pulse`.
- Left out: numbers without `min` and `max`, strings, colours, points, monitors, blades of `addBlade`.
- Owners: `<name>/<folder or page title>/...`; each tab page is one owner.
- Target: `<owner>:<key>` of a binding, `<owner>:<title>` of a button.
- Changes: polled once per frame, as lil-gui; Tweakpane has no event for added blades.
- Write: `controller.value.setRawValue(value, { last: false })`; read: the bound object.
- Hidden API used: `controller.value`, view elements; the slider step through a private field, pinned by a test.
