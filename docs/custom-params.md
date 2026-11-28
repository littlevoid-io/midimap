# Custom params and adapters

Params from code, or from a GUI library Midimap has no adapter for. Contract and drags: [adapters.md](adapters.md).

## Params from code

```ts
import { createMidimap, ObjectAdapter } from '@littlevoid/midimap';

const params = new ObjectAdapter('app', {
  speed: { style: 'float', low: 0, high: 10, value: 1 },
  'look/mode': { style: 'menu', options: ['Soft', 'Hard'], value: 0 },
  'look/flash': { style: 'pulse', value: 0 },
});

const midimap = createMidimap();
midimap.add(params);
midimap.bind([params.target('speed')], 'k1'); // or drag: startDrag(event, targets, owners)

params.watch((change) => { /* change.kind === 'values': read params.fields[path].value */ });
params.set('speed', 2); // the app changes a value
```

- Key: `<folder>/<key>`; target: `<panel>/<folder>:<key>`.
- Styles: `float`, `int`, `toggle`, `momentary`, `pulse`, `menu`.
- Source: `web/src/host/objects.ts`.

## Custom adapter

Implement `Adapter` and pass it to `midimap.add`:

| Member | Returns or does |
|---|---|
| `params()` | The params in panel order: `id` (`<owner>:<name>`), `label`, `style`, range or `options` |
| `read(target)` | The value in the units of its style |
| `write(target, value)` | Sets the value; a pulse fires above 0 |
| `watch(changed)` | Reports `values`, `params` and `active` changes; returns its removal |
| `active()` | The owner the user works in, or `null` |
| `actions?()`, `open?(owner)` | Button-only functions; shows the folder of a binding |

- Contract: `web/src/host/adapter.ts`.
- Smallest implementation: `web/src/host/objects.ts`.
- With drag tabs on a library's rows: `web/src/adapters/lilgui.ts`.
- Drags from own elements: `startDrag(event, targets, owners)`, `endDrag()`.
