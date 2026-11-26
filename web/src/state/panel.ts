// The panel as the host last sent it, and the intents of the page.
import { computed, ref, shallowRef } from 'vue'
import type { Act, Snapshot, Target, Update } from '../protocol'
import { ranged, swept, toggled, type Held } from '../select'
import { classify, SELECTION } from '../selection'
import { send } from './host'
import { settle } from './preview'

export const snapshot = shallowRef<Snapshot | null>(null)
// The status of the host, or why there is none.
export const status = ref('')
// The host builds the page again (`Rebuildpanel`); the new page starts without it.
export const building = ref(false)
export const controls = computed(() => snapshot.value?.controls ?? [])
// The selected controls, in profile order (the host holds the selection).
export const picked = computed(() => {
  const names = new Set(snapshot.value?.selected)
  return controls.value.filter((control) => names.has(control.control))
})
// What is selected: the one place that tells one control, several and a whole group apart.
export const selection = computed(() => classify(picked.value, controls.value))
// The selected control when it is one (the one selected binding beside controls without one), and its binding.
export const selected = computed(() => selection.value.control)
export const binding = computed<Target | null>(() =>
  selected.value?.target ? { kind: 'control', name: selected.value.control } : null,
)
// The pinned controls: a drop there does nothing.
export const pins = computed(
  () => new Set(controls.value.filter((control) => control.pinned).map((control) => control.control)),
)
// The control a Shift click selects from.
let anchor = ''

export function update(message: Snapshot): void {
  snapshot.value = message
  status.value = message.status
}

// The host is gone, for `reason`.
export function closed(reason: string): void {
  status.value = reason
}

// No state of a host: before the first one, and after an unmount.
export function clear(): void {
  snapshot.value = null
  status.value = ''
  building.value = false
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

// The edit of an action of the tab bar on `target`.
export function acting(action: Act['action'], target: Target): Act {
  return { type: 'act', action, target, control: '', insert: false, page: 0 }
}

// An action of the tab bar on `target`.
export function act(action: Act['action'], target: Target): void {
  send(acting(action, target))
}

// Binds the selected controls that have a default binding to it again. The marks of its preview stay until the new
// state arrives.
export function restore(): void {
  settle()
  act('restore', SELECTION)
}

// Opens the parameter dialogs of the operators the bindings of `target` drive, each once.
export function openParameters(target: Target): void {
  send({ type: 'open', target })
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

// Binds the button `control` to the action `target` on every page of the layer shown (`shift`: of the Shift layer,
// where '' removes its row).
export function assign(control: string, target: string, shift = false): void {
  send({ type: 'update', target: { kind: 'control', name: control }, properties: { action: target, shift } })
}

// Sets the mapping curve of the rows of `target` (a name of `utils/easing`).
export function recurve(target: Target, curve: string): void {
  send({ type: 'update', target, properties: { curve } })
}
