// The presets of midimap (`docs/presets.md`): the named presets in the preset folder, the current one ('' for the
// live state), and the preset actions of the page. They work in both modes.
import { computed, ref } from 'vue'
import { enabled } from '../presets'
import type { Target } from '../protocol'
import { send } from './host'
import { act, snapshot } from './panel'

export const presets = computed(() => snapshot.value?.presets ?? [])
// The current preset ('' for the live state) and whether the values or the map differ from it.
export const current = computed(() => snapshot.value?.preset ?? '')
export const differs = computed(() => snapshot.value?.differs ?? false)
export const actions = computed(() => enabled(current.value, differs.value))
// New was clicked: the name field opens once the new preset is current.
export const naming = ref(false)

// The preset `name` ('' for the live state); the host takes the current preset for `reset`, `save` and a rename.
function presetTarget(name: string): Target {
  return { kind: 'preset', name }
}

// Recalls the preset `name`; '' recalls the live state.
export function recall(name: string): void {
  act('recall', presetTarget(name))
}

// A new preset of the map and the values (a copy of the live state); it becomes current and its name field opens.
export function createPreset(): void {
  naming.value = true
  act('add', presetTarget(''))
}

// A copy of the files of the preset `name`; the current preset stays.
export function duplicatePreset(name: string): void {
  act('add', presetTarget(name))
}

export function savePreset(): void {
  act('save', presetTarget(current.value))
}

export function resetPreset(): void {
  act('reset', presetTarget(current.value))
}

// Deletes the preset `name`; the current one returns to the live state.
export function removePreset(name: string): void {
  act('remove', presetTarget(name))
}

export function renamePreset(name: string): void {
  send({ type: 'update', target: presetTarget(current.value), properties: { name } })
}
