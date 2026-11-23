// The surface of the fixture host: the position of every bound control, presets in memory, mode, page, selection.
// `answer` applies a message of the page; the rules are rough stand-ins for those of the host.
import type { Act, Bindings, ControlState, Snapshot, ToHost } from '../protocol'
import { BINDINGS, LAYOUT, type Binding } from './layout'

const ITEMS = ['Sparse', 'Random', 'Harmonic', 'Simplex']
const PAGES = 3
const surface = {
  mode: 'edit' as Snapshot['mode'],
  page: 1,
  selected: [] as string[],
  preset: 'intro',
  values: new Map(Object.keys(BINDINGS).map((name) => [name, BINDINGS[name].type === 'float' ? 0.5 : 0])),
  presets: new Map<string, Map<string, number>>(),
  folder: new URLSearchParams(location.search).get('folder') !== '0',
  editDrive: new URLSearchParams(location.search).get('editdrive') !== '0',
}
surface.presets.set('intro', new Map(surface.values))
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
  const changed = saved !== undefined && Math.abs(saved - position) > 1e-6
  const values = { text: textOf(binding, position), position, index: indexOf(binding, position), changed }
  return { ...control, target: `geo1:${binding.label}`, ...values, ...binding }
}

export function snapshotOf(): Snapshot {
  const controls = LAYOUT.map(stateOf)
  const { mode, editDrive, page, selected, preset } = surface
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
    preset,
    differs,
    note: '',
  }
}

export function bindingsOf(): Bindings {
  const presets = [...surface.presets.keys()].sort()
  return { type: 'bindings', bindings: [], unsorted: [], restorable: [], presets, folder: surface.folder }
}

// A toggle flips on a press; a value with steps takes the nearest step.
function drive(name: string, value: number): void {
  const binding = BINDINGS[name]
  const steps = binding?.steps ?? 0
  if (binding?.type === 'toggle' && value) surface.values.set(name, 1 - (surface.values.get(name) ?? 0))
  else if (binding && binding.type !== 'toggle')
    surface.values.set(name, steps ? Math.round(value * (steps - 1)) / (steps - 1) : value)
}

function recall(name: string): void {
  const saved = surface.presets.get(name)
  if (!saved) return
  surface.values = new Map(saved)
  surface.preset = name
}

function create(): void {
  let number = 1
  while (surface.presets.has(`preset${number}`)) number += 1
  surface.presets.set(`preset${number}`, new Map(surface.values))
  surface.preset = `preset${number}`
}

function rename(name: string): void {
  const saved = surface.presets.get(surface.preset)
  if (!saved || surface.presets.has(name)) return
  surface.presets.delete(surface.preset)
  surface.presets.set(name, saved)
  surface.preset = name
}

function remove(): void {
  surface.presets.delete(surface.preset)
  surface.preset = ''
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
  else if (action === 'add') create()
  else if (action === 'remove') remove()
}

function act({ action, target }: Act): void {
  if (target.kind === 'preset') return presetAct(action, target.name)
  if (action !== 'reset') return
  const grouped = Object.keys(BINDINGS).filter((name) => BINDINGS[name].group === target.name)
  reset(target.kind === 'control' ? [target.name] : target.kind === 'group' ? grouped : surface.selected)
}

// Applies `message`; true when the list of presets may have changed.
export function answer(message: ToHost): boolean {
  if (message.type === 'switch') surface.mode = message.mode
  else if (message.type === 'drive' && (surface.mode === 'perform' || surface.editDrive))
    drive(message.control, message.value)
  else if (message.type === 'select') surface.selected = message.controls
  else if (message.type === 'page') surface.page = Math.min(Math.max(surface.page + message.step, 1), PAGES)
  else if (message.type === 'act') act(message)
  else if (message.type === 'update' && message.properties.name) rename(message.properties.name)
  return message.type === 'act' || message.type === 'update'
}
