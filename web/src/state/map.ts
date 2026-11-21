// The map as the host last sent it, and the intents of the page.
import { computed, ref, shallowRef } from 'vue'
import type { Act, ControlState, Snapshot, Target } from '../protocol'
import { send } from './host'

const CLOSED = 'not connected: the map is off, or the address lacks ?key= with the key of this session'

export const snapshot = shallowRef<Snapshot | null>(null)
// The status of the host, or why there is none.
export const status = ref('')
export const controls = computed(() => snapshot.value?.controls ?? [])
export const selected = computed(() => controls.value.find((control) => control.control === snapshot.value?.selected))
// The controls of the group of the selected control: a group of the map by its name, or the auto group.
export const grouped = computed(() => controls.value.filter((control) => inGroup(control, selected.value)))

// What the tab bar acts on: the binding of the selected control, and the group it is in.
export const binding = computed<Target | null>(() =>
  selected.value?.target ? { kind: 'control', name: selected.value.control } : null,
)
export const group = computed<Target | null>(() => {
  const lead = grouped.value[0]
  return lead ? { kind: lead.auto ? 'auto' : 'group', name: lead.group } : null
})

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

// An action of the tab bar on `target`.
export function act(action: Act['action'], target: Target): void {
  send({ type: 'act', action, target, control: '', insert: false })
}

// Sets the color of the rows of `target` (`rrggbb`; '' for the default color).
export function recolor(target: Target, color: string): void {
  send({ type: 'update', target, properties: { color } })
}
