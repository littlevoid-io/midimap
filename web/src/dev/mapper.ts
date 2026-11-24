// The mapper of the fixture host: mode, page, selection, the layer shown; values and presets: `presets.ts`. `answer`
// applies a message of the page; the rules are rough stand-ins for those of the host.
import type { Act, Bindings, ControlState, Snapshot, ToHost } from '../protocol'
import { BINDINGS, HOLD, LAYOUT, type Binding } from './layout'
import { byName } from './names'
import { boundOf, pageAct, pages, turn } from './pages'
import { presetAct, rename, reset, store } from './presets'

const ITEMS = ['Sparse', 'Random', 'Harmonic', 'Simplex']
const mapper = {
  mode: 'edit' as Snapshot['mode'],
  selected: [] as string[],
  editDrive: new URLSearchParams(location.search).get('editdrive') !== '0',
  positions: new URLSearchParams(location.search).get('positions') !== '0',
  // The layer shown, set by its last event: a pick, or a press or release of the hold (`HOLD`). The fixture has rows
  // on layer 1 only: on another layer every binding falls through.
  layer: 1,
}

function indexOf(binding: Binding, position: number): number | null {
  return binding.steps ? Math.round(position * (binding.steps - 1)) : null
}

function textOf(binding: Binding, position: number): string {
  const index = indexOf(binding, position) ?? 0
  if (binding.type === 'menu') return ITEMS[index]
  if (binding.type === 'int') return String(index)
  if (binding.type === 'float') return (binding.origin ? position * 2 - 1 : position).toFixed(2)
  return position ? 'on' : 'off'
}

function stateOf(control: ControlState): ControlState {
  const binding = BINDINGS[control.control]
  if (!binding) return control
  const position = store.values.get(control.control) ?? 0
  const saved = store.presets.get(store.preset)?.get(control.control)
  const changed = store.preset !== '' && saved !== undefined && Math.abs(saved - position) > 1e-6
  const values = { text: textOf(binding, position), position, index: indexOf(binding, position), changed }
  return { ...control, target: `geo1:${binding.label}`, curve: 'Linear.None', ...values, ...binding }
}

export function snapshotOf(): Snapshot {
  const controls = LAYOUT.map(stateOf)
  const { mode, editDrive, positions, selected } = mapper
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
    draft: pages.page > pages.count,
    presets,
    preset: store.preset,
    differs,
    note: '',
    layer: mapper.layer,
    layers: 2,
  }
}

export function bindingsOf(): Bindings {
  return { type: 'bindings', bindings: boundOf(), unsorted: [], restorable: [], unpinnable: [] }
}

// A toggle flips on a press; a value with steps takes the nearest step. The hold shows layer 2 while pressed.
function drive(name: string, value: number): void {
  const binding = BINDINGS[name]
  const steps = binding?.steps ?? 0
  if (binding?.target === HOLD) mapper.layer = value ? 2 : 1
  else if (binding?.type === 'toggle' && value) store.values.set(name, 1 - (store.values.get(name) ?? 0))
  else if (binding && binding.type !== 'toggle')
    store.values.set(name, steps ? Math.round(value * (steps - 1)) / (steps - 1) : value)
}

function act({ action, target, page }: Act): void {
  if (target.kind === 'preset') return presetAct(action, target.name)
  if (target.kind === 'page') return pageAct(action, target.name, page)
  if (action !== 'reset') return
  const grouped = Object.keys(BINDINGS).filter((name) => BINDINGS[name].group === target.name)
  reset(target.kind === 'control' ? [target.name] : target.kind === 'group' ? grouped : mapper.selected)
}

// Applies `message`.
export function answer(message: ToHost): void {
  if (message.type === 'switch') mapper.mode = message.mode
  else if (message.type === 'drive' && (mapper.mode === 'perform' || mapper.editDrive))
    drive(message.control, message.value)
  else if (message.type === 'select') mapper.selected = message.controls
  else if (message.type === 'page') turn(message.step)
  else if (message.type === 'layer') mapper.layer = message.layer
  else if (message.type === 'act') act(message)
  else if (message.type === 'update' && message.properties.name) rename(message.properties.name)
}
