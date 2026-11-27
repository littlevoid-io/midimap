// The answers of the fixture host to the messages of the page, and the state it sends: mode, page, selection
// (`view`); layers: `layers.ts`; values and presets: `presets.ts`. `answer` applies a message of the page; the rules
// are rough stand-ins for those of the host.
import { LINEAR } from '../curves'
import type { Act, Bindings, ControlState, Snapshot, ToHost } from '../protocol'
import { holdLayer, layerCount, pickLayer, shifted, shownLayer, stepLayer } from './layers'
import { BINDINGS, HOLD, LAYOUT, SHIFTS, type Binding } from './layout'
import { byName } from './names'
import { boundOf, pageAct, pages, turn } from './pages'
import { presetAct, rename, reset, store } from './presets'
import { numberText } from './text'

const ITEMS = ['Sparse', 'Random', 'Harmonic', 'Simplex']
const view = {
  mode: 'edit' as Snapshot['mode'],
  selected: [] as string[],
  editDrive: new URLSearchParams(location.search).get('editdrive') !== '0',
  positions: new URLSearchParams(location.search).get('positions') !== '0',
  exposed: new URLSearchParams(location.search).get('exposed') === '1',
}

// The binding of `name`: its Shift binding while shifted, else its binding.
function bindingOf(name: string): Binding | undefined {
  return (shifted() && SHIFTS[name]) || BINDINGS[name]
}

function indexOf(binding: Binding, position: number): number | null {
  return binding.steps ? Math.round(position * (binding.steps - 1)) : null
}

function textOf(binding: Binding, position: number): string {
  const index = indexOf(binding, position) ?? 0
  if (binding.type === 'menu') return ITEMS[index]
  if (binding.type === 'int') return String(index)
  if (binding.type === 'float') return numberText(binding.origin ? position * 2 - 1 : position)
  return position ? 'On' : 'Off'
}

function stateOf(control: ControlState): ControlState {
  const binding = bindingOf(control.control)
  if (!binding) return control
  const position = store.values.get(control.control) ?? 0
  const saved = store.presets.get(store.preset)?.get(control.control)
  const changed = store.preset !== '' && saved !== undefined && Math.abs(saved - position) > 1e-6
  const values = { text: textOf(binding, position), position, index: indexOf(binding, position), changed }
  return { ...control, target: `geo1:${binding.label}`, curve: LINEAR, ...values, ...binding }
}

// The actions a button can take, for its menu (the fixture binds none).
const ACTIONS: Snapshot['actions'] = [
  { target: 'page.next', label: 'Next page', source: 'Pages' },
  { target: 'page.previous', label: 'Previous page', source: 'Pages' },
  { target: 'layer.shift', label: 'Shift Layer', source: 'Layers' },
]

export function snapshotOf(): Snapshot {
  const controls = LAYOUT.map(stateOf)
  const { mode, editDrive, positions, exposed, selected } = view
  const presets = [...store.presets.keys()].sort(byName)
  const differs = controls.some((control) => control.changed)
  return {
    type: 'state',
    controls,
    page: pages.page,
    pages: Math.max(pages.count, pages.page),
    selected,
    status: 'ready',
    device: 'Launch Control XL 3',
    mode,
    editDrive,
    positions,
    exposed,
    draft: pages.page > pages.count,
    presets,
    preset: store.preset,
    differs,
    note: '',
    layer: shownLayer(),
    layers: layerCount(),
    actions: ACTIONS,
    shifts: Object.fromEntries(Object.entries(SHIFTS).map(([name, binding]) => [name, binding.target ?? ''])),
  }
}

export function bindingsOf(): Bindings {
  return { type: 'bindings', bindings: boundOf(), unsorted: [], restorable: [], unpinnable: [] }
}

// A toggle flips on a press; a value with steps takes the nearest step. Shift Layer holds while pressed; a layer
// step moves the current layer on a press.
function drive(name: string, value: number): void {
  const binding = bindingOf(name)
  const steps = binding?.steps ?? 0
  if (binding?.target === HOLD) holdLayer(value > 0)
  else if (binding?.type === 'action') return void (value && stepLayer(binding.target ?? ''))
  else if (binding?.type === 'toggle' && value) store.values.set(name, 1 - (store.values.get(name) ?? 0))
  else if (binding && binding.type !== 'toggle')
    store.values.set(name, steps ? Math.round(value * (steps - 1)) / (steps - 1) : value)
}

function act({ action, target, page }: Act): void {
  if (target.kind === 'preset') return presetAct(action, target.name)
  if (target.kind === 'page') return pageAct(action, target.name, page)
  if (action !== 'reset') return
  const grouped = Object.keys(BINDINGS).filter((name) => BINDINGS[name].group === target.name)
  reset(target.kind === 'control' ? [target.name] : target.kind === 'group' ? grouped : view.selected)
}

// Applies `message`.
export function answer(message: ToHost): void {
  if (message.type === 'switch') view.mode = message.mode
  else if (message.type === 'drive' && (view.mode === 'perform' || view.editDrive))
    drive(message.control, message.value)
  else if (message.type === 'select') view.selected = message.controls
  else if (message.type === 'page') turn(message.step)
  else if (message.type === 'layer') pickLayer(message.layer)
  else if (message.type === 'act') act(message)
  else if (message.type === 'update' && message.properties.name) rename(message.properties.name)
}
