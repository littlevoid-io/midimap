// The map as the host last sent it, and the intents of the page.
import { computed, ref, shallowRef } from 'vue'
import type { Act, ControlState, Snapshot, Target, Update } from '../protocol'
import { ranged, swept, toggled, type Held } from '../select'
import { send } from './host'
import { settle } from './preview'

const CLOSED = 'not connected: the map is off, or the address lacks ?key= with the key of this session'

export const snapshot = shallowRef<Snapshot | null>(null)
// The status of the host, or why there is none.
export const status = ref('')
export const controls = computed(() => snapshot.value?.controls ?? [])
// The selected controls, in profile order; `selected` when it is one.
export const picked = computed(() => {
  const names = new Set(snapshot.value?.selected)
  return controls.value.filter((control) => names.has(control.control))
})
export const selected = computed(() => (picked.value.length === 1 ? picked.value[0] : undefined))
// The pinned controls: a drop there does nothing.
export const pins = computed(
  () => new Set(controls.value.filter((control) => control.pinned).map((control) => control.control)),
)
// The controls of the group every selected control is in: a group of the map by its name, or the auto group.
const member = computed(() =>
  picked.value.every((control) => inGroup(control, picked.value[0])) ? picked.value[0] : undefined,
)
export const grouped = computed(() => controls.value.filter((control) => inGroup(control, member.value)))
// What the tab bar acts on: the group of the selection, and the binding of the selected control or the bindings of
// several selected controls (the host holds the selection).
export const binding = computed<Target | null>(() =>
  selected.value?.target ? { kind: 'control', name: selected.value.control } : null,
)
export const group = computed<Target | null>(() => {
  const lead = grouped.value[0]
  return lead ? { kind: lead.auto ? 'auto' : 'group', name: lead.group } : null
})
export const SELECTION: Target = { kind: 'selection', name: '' }
// The control a Shift click selects from.
let anchor = ''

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

// Selects `names`, in place of the selection before.
export function select(names: string[]): void {
  send({ type: 'select', controls: names })
}

// A click on the control `name`: it is the selection. With Ctrl it joins or leaves the selection. With Shift the
// selection is the bound controls from the anchor (the control clicked last, or else the first selected) to it.
export function click(name: string, held: Held): void {
  const from = picked.value.find((control) => control.control === anchor) ?? picked.value[0]
  const to = controls.value.find((control) => control.control === name)
  if (held.shift && from && to) return select(ranged(controls.value, from, to))
  anchor = name
  select(held.ctrl ? toggled(snapshot.value?.selected ?? [], name) : [name])
}

// A rectangle over the controls `names`.
export function sweep(names: string[], held: Held): void {
  select(swept(snapshot.value?.selected ?? [], names, held))
}

export function turn(step: number): void {
  send({ type: 'page', step })
}

// An action of the tab bar on `target`.
export function act(action: Act['action'], target: Target): void {
  send({ type: 'act', action, target, control: '', insert: false })
}

// Names the group `target` `name`.
export function rename(target: Target, name: string): void {
  send({ type: 'update', target, properties: { group: name } })
}

// The edit that pins the rows of `target` on every page, or unpins them onto the page shown.
export function pinning(target: Target, pin: boolean): Update {
  return { type: 'update', target, properties: { pin } }
}

// Pins or unpins the rows of `target`. The marks of its preview stay until the new state arrives.
export function pin(target: Target, on: boolean): void {
  settle()
  send(pinning(target, on))
}

// Sets the color of the rows of `target` (`rrggbb`; '' for the default color).
export function recolor(target: Target, color: string): void {
  send({ type: 'update', target, properties: { color } })
}
