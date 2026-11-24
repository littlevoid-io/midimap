// The mapper of the fixture host: the position of every bound control, presets and the live state in memory, mode,
// page, selection. `answer` applies a message of the page; the rules are rough stand-ins for those of the host.
import type { Act, Bindings, ControlState, Snapshot, ToHost } from '../protocol'
import { BINDINGS, LAYOUT, type Binding } from './layout'
import { byName, copyName, freeName } from './names'
import { boundOf, pageAct, pages, turn } from './pages'

const ITEMS = ['Sparse', 'Random', 'Harmonic', 'Simplex']
const mapper = {
  mode: 'edit' as Snapshot['mode'],
  selected: [] as string[],
  preset: 'intro',
  values: new Map(Object.keys(BINDINGS).map((name) => [name, BINDINGS[name].type === 'float' ? 0.5 : 0])),
  presets: new Map<string, Map<string, number>>(),
  // The live state (preset ''): kept when the mapper leaves it.
  live: new Map<string, number>(),
  editDrive: new URLSearchParams(location.search).get('editdrive') !== '0',
  positions: new URLSearchParams(location.search).get('positions') !== '0',
  // The layer picked. The fixture has rows on layer 1 only: on another layer every binding falls through.
  layer: 1,
}
mapper.presets.set('intro', new Map(mapper.values))
mapper.live = new Map(mapper.values)
mapper.presets.set('outro', new Map([...mapper.values].map(([name]) => [name, 0.2])))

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
  const position = mapper.values.get(control.control) ?? 0
  const saved = mapper.presets.get(mapper.preset)?.get(control.control)
  const changed = mapper.preset !== '' && saved !== undefined && Math.abs(saved - position) > 1e-6
  const values = { text: textOf(binding, position), position, index: indexOf(binding, position), changed }
  return { ...control, target: `geo1:${binding.label}`, curve: 'Linear.None', ...values, ...binding }
}

export function snapshotOf(): Snapshot {
  const controls = LAYOUT.map(stateOf)
  const { mode, editDrive, positions, selected, preset } = mapper
  const presets = [...mapper.presets.keys()].sort(byName)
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
    preset,
    differs,
    note: '',
    layer: mapper.layer,
    held: 0,
    layers: 2,
  }
}

export function bindingsOf(): Bindings {
  return { type: 'bindings', bindings: boundOf(), unsorted: [], restorable: [], unpinnable: [] }
}

// A toggle flips on a press; a value with steps takes the nearest step.
function drive(name: string, value: number): void {
  const binding = BINDINGS[name]
  const steps = binding?.steps ?? 0
  if (binding?.type === 'toggle' && value) mapper.values.set(name, 1 - (mapper.values.get(name) ?? 0))
  else if (binding && binding.type !== 'toggle')
    mapper.values.set(name, steps ? Math.round(value * (steps - 1)) / (steps - 1) : value)
}

// Leaving the live state keeps it; '' recalls it.
function recall(name: string): void {
  const saved = name ? mapper.presets.get(name) : mapper.live
  if (!saved) return
  if (!mapper.preset) mapper.live = new Map(mapper.values)
  mapper.values = new Map(saved)
  mapper.preset = name
}

function create(): void {
  const name = freeName(mapper.presets.keys())
  if (!mapper.preset) mapper.live = new Map(mapper.values)
  mapper.presets.set(name, new Map(mapper.values))
  mapper.preset = name
}

// A copy of the preset `name`; of the live state: `create`.
function duplicate(name: string): void {
  const saved = mapper.presets.get(name)
  if (!saved) return create()
  mapper.presets.set(copyName(name, mapper.presets.keys()), new Map(saved))
}

function rename(name: string): void {
  const saved = mapper.presets.get(mapper.preset)
  if (!saved || mapper.presets.has(name)) return
  mapper.presets.delete(mapper.preset)
  mapper.presets.set(name, saved)
  mapper.preset = name
}

// Deletes the preset `name`; the current one returns to the live state.
function remove(name: string): void {
  mapper.presets.delete(name)
  if (name === mapper.preset) [mapper.values, mapper.preset] = [new Map(mapper.live), '']
}

// The values of `names` back to the current preset.
function reset(names: string[]): void {
  const saved = mapper.presets.get(mapper.preset)
  for (const name of names) mapper.values.set(name, saved?.get(name) ?? mapper.values.get(name) ?? 0)
}

function presetAct(action: Act['action'], name: string): void {
  if (action === 'recall') recall(name)
  else if (action === 'reset') recall(mapper.preset)
  else if (action === 'save') mapper.presets.set(mapper.preset, new Map(mapper.values))
  else if (action === 'add') duplicate(name)
  else if (action === 'remove') remove(name)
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
