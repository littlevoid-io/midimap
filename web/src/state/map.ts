// The map as the host last sent it, and the intents of the page.
import { computed, ref, shallowRef } from 'vue'
import type { ControlState, Snapshot } from '../protocol'
import { send } from './host'

const CLOSED = 'not connected: the map is off, or the address lacks ?key= with the key of this session'

export const snapshot = shallowRef<Snapshot | null>(null)
// The status of the host, or why there is none.
export const status = ref('')
export const controls = computed(() => snapshot.value?.controls ?? [])
export const selected = computed(() => controls.value.find((control) => control.control === snapshot.value?.selected))
// The controls of the group of the selected control: a group of the map by its name, or the auto group.
export const grouped = computed(() => controls.value.filter((control) => inGroup(control, selected.value)))

function inGroup(control: ControlState, lead: ControlState | undefined): boolean {
  return Boolean(lead?.group) && control.group === lead?.group && control.auto === lead.auto
}

export function update(message: Snapshot): void {
  snapshot.value = message
  status.value = message.status
}

export function closed(): void {
  status.value = CLOSED
}

export function select(control: string): void {
  send({ type: 'select', control })
}

export function turn(step: number): void {
  send({ type: 'page', step })
}

// Clears the binding of the selected control.
export function clear(): void {
  if (selected.value) send({ type: 'clear', control: selected.value.control })
}
