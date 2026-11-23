// The surface of the fixture host: the position of every bound control, presets and the live state in memory, mode,
// page, selection. `answer` applies a message of the page; the rules are rough stand-ins for those of the host.
import type { Act, Bindings, ControlState, Snapshot, ToHost } from '../protocol'
import { BINDINGS, LAYOUT, type Binding } from './layout'
import { byName, copyName, freeName } from './names'

const ITEMS = ['Sparse', 'Random', 'Harmonic', 'Simplex']
// The last page stands in for the draft of the host.
const PAGES = 3
const surface = {
  mode: 'edit' as Snapshot['mode'],
  page: 1,
  selected: [] as string[],
  preset: 'intro',
  values: new Map(Object.keys(BINDINGS).map((name) => [name, BINDINGS[name].type === 'float' ? 0.5 : 0])),
  presets: new Map<string, Map<string, number>>(),
  // The live state (preset ''): kept when the surface leaves it.
  live: new Map<string, number>(),
  editDrive: new URLSearchParams(location.search).get('editdrive') !== '0',
  positions: new URLSearchParams(location.search).get('positions') !== '0',
}
surface.presets.set('intro', new Map(surface.values))
surface.live = new Map(surface.values)
surface.presets.set('outro', new Map([...surface.values].map(([name]) => [name, 0.2])))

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
  const position = surface.values.get(control.control) ?? 0
  const saved = surface.presets.get(surface.preset)?.get(control.control)
  const changed = surface.preset !== '' && saved !== undefined && Math.abs(saved - position) > 1e-6
  const values = { text: textOf(binding, position), position, index: indexOf(binding, position), changed }
  return { ...control, target: `geo1:${binding.label}`, ...values, ...binding }
}

export function snapshotOf(): Snapshot {
  const controls = LAYOUT.map(stateOf)
  const { mode, editDrive, positions, page, selected, preset } = surface
  const presets = [...surface.presets.keys()].sort(byName)
  const differs = controls.some((control) => control.changed)
  return {
    type: 'state',
    controls,
    page,
    pages: PAGES,
    selected,
    status: 'ready',
    device: 'Launch Control XL 3',
    mode,
    editDrive,
    positions,
    draft: page === PAGES,
    presets,
    preset,
    differs,
    note: '',
  }
}

export function bindingsOf(): Bindings {
  return { type: 'bindings', bindings: [], unsorted: [], restorable: [], unpinnable: [] }
}

// A toggle flips on a press; a value with steps takes the nearest step.
function drive(name: string, value: number): void {
  const binding = BINDINGS[name]
  const steps = binding?.steps ?? 0
  if (binding?.type === 'toggle' && value) surface.values.set(name, 1 - (surface.values.get(name) ?? 0))
  else if (binding && binding.type !== 'toggle')
    surface.values.set(name, steps ? Math.round(value * (steps - 1)) / (steps - 1) : value)
}

// Leaving the live state keeps it; '' recalls it.
function recall(name: string): void {
  const saved = name ? surface.presets.get(name) : surface.live
  if (!saved) return
  if (!surface.preset) surface.live = new Map(surface.values)
  surface.values = new Map(saved)
  surface.preset = name
}

function create(): void {
  const name = freeName(surface.presets.keys())
  if (!surface.preset) surface.live = new Map(surface.values)
  surface.presets.set(name, new Map(surface.values))
  surface.preset = name
}

// A copy of the preset `name`; of the live state: `create`.
function duplicate(name: string): void {
  const saved = surface.presets.get(name)
  if (!saved) return create()
  surface.presets.set(copyName(name, surface.presets.keys()), new Map(saved))
}

function rename(name: string): void {
  const saved = surface.presets.get(surface.preset)
  if (!saved || surface.presets.has(name)) return
  surface.presets.delete(surface.preset)
  surface.presets.set(name, saved)
  surface.preset = name
}

// Deletes the preset `name`; the current one returns to the live state.
function remove(name: string): void {
  surface.presets.delete(name)
  if (name === surface.preset) [surface.values, surface.preset] = [new Map(surface.live), '']
}

// The values of `names` back to the current preset.
function reset(names: string[]): void {
  const saved = surface.presets.get(surface.preset)
  for (const name of names) surface.values.set(name, saved?.get(name) ?? surface.values.get(name) ?? 0)
}

function presetAct(action: Act['action'], name: string): void {
  if (action === 'recall') recall(name)
  else if (action === 'reset') recall(surface.preset)
  else if (action === 'save') surface.presets.set(surface.preset, new Map(surface.values))
  else if (action === 'add') duplicate(name)
  else if (action === 'remove') remove(name)
}

function act({ action, target }: Act): void {
  if (target.kind === 'preset') return presetAct(action, target.name)
  if (action !== 'reset') return
  const grouped = Object.keys(BINDINGS).filter((name) => BINDINGS[name].group === target.name)
  reset(target.kind === 'control' ? [target.name] : target.kind === 'group' ? grouped : surface.selected)
}

// Applies `message`.
export function answer(message: ToHost): void {
  if (message.type === 'switch') surface.mode = message.mode
  else if (message.type === 'drive' && (surface.mode === 'perform' || surface.editDrive))
    drive(message.control, message.value)
  else if (message.type === 'select') surface.selected = message.controls
  else if (message.type === 'page') surface.page = Math.min(Math.max(surface.page + message.step, 1), PAGES)
  else if (message.type === 'act') act(message)
  else if (message.type === 'update' && message.properties.name) rename(message.properties.name)
}
