// The presets of the surface (`docs/presets.md`): the names in the preset folder, the current one, and the preset
// actions of the page. They work in both modes.
import { computed, ref, shallowRef } from 'vue'
import { enabled } from '../presets'
import type { Bindings, Target } from '../protocol'
import { send } from './host'
import { act, snapshot } from './map'

// The presets in the folder, by name; `folder`: presets are on (the host has a preset folder).
export const presets = shallowRef<string[]>([])
export const folder = ref(false)
// The current preset ('' for none) and whether the surface differs from it.
export const current = computed(() => snapshot.value?.preset ?? '')
export const differs = computed(() => snapshot.value?.differs ?? false)
export const actions = computed(() => enabled(current.value, differs.value))
// New was clicked: the name field opens once the new preset is current.
export const naming = ref(false)

export function listed(message: Bindings): void {
  presets.value = message.presets
  folder.value = message.folder
}

// The preset `name`; the host reads no name for `add`, and takes the current preset for the other actions.
function presetTarget(name: string): Target {
  return { kind: 'preset', name }
}

export function recall(name: string): void {
  act('recall', presetTarget(name))
}

export function createPreset(): void {
  naming.value = true
  act('add', presetTarget(''))
}

export function savePreset(): void {
  act('save', presetTarget(current.value))
}

export function resetPreset(): void {
  act('reset', presetTarget(current.value))
}

export function removePreset(): void {
  act('remove', presetTarget(current.value))
}

export function renamePreset(name: string): void {
  send({ type: 'update', target: presetTarget(current.value), properties: { name } })
}
