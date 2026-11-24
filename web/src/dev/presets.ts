// The values and presets of the fixture host, in memory: the position of every bound control, the named presets, the
// current one ('' : the live state) and the live state, kept while a preset is current.
import type { Act } from '../protocol'
import { BINDINGS } from './layout'
import { copyName, freeName } from './names'

export const store = {
  preset: 'intro',
  values: new Map(Object.keys(BINDINGS).map((name) => [name, BINDINGS[name].type === 'float' ? 0.5 : 0])),
  presets: new Map<string, Map<string, number>>(),
  live: new Map<string, number>(),
}
store.presets.set('intro', new Map(store.values))
store.live = new Map(store.values)
store.presets.set('outro', new Map([...store.values].map(([name]) => [name, 0.2])))

// Leaving the live state keeps it; '' recalls it.
function recall(name: string): void {
  const saved = name ? store.presets.get(name) : store.live
  if (!saved) return
  if (!store.preset) store.live = new Map(store.values)
  store.values = new Map(saved)
  store.preset = name
}

function create(): void {
  const name = freeName(store.presets.keys())
  if (!store.preset) store.live = new Map(store.values)
  store.presets.set(name, new Map(store.values))
  store.preset = name
}

// A copy of the preset `name`; of the live state: `create`.
function duplicate(name: string): void {
  const saved = store.presets.get(name)
  if (!saved) return create()
  store.presets.set(copyName(name, store.presets.keys()), new Map(saved))
}

export function rename(name: string): void {
  const saved = store.presets.get(store.preset)
  if (!saved || store.presets.has(name)) return
  store.presets.delete(store.preset)
  store.presets.set(name, saved)
  store.preset = name
}

// Deletes the preset `name`; the current one returns to the live state.
function remove(name: string): void {
  store.presets.delete(name)
  if (name === store.preset) [store.values, store.preset] = [new Map(store.live), '']
}

// The values of `names` back to the current preset.
export function reset(names: string[]): void {
  const saved = store.presets.get(store.preset)
  for (const name of names) store.values.set(name, saved?.get(name) ?? store.values.get(name) ?? 0)
}

export function presetAct(action: Act['action'], name: string): void {
  if (action === 'recall') recall(name)
  else if (action === 'reset') recall(store.preset)
  else if (action === 'save') store.presets.set(store.preset, new Map(store.values))
  else if (action === 'add') duplicate(name)
  else if (action === 'remove') remove(name)
}
