// The pages of the map: the bindings of every page (for the overview) and the page intents.
import { computed, shallowRef } from 'vue'
import type { Bindings, Bound, Target } from '../protocol'
import { restoring } from '../selection'
import { act, selection, snapshot, turn } from './map'

// The first binding of each control on every page, as the host last sent them.
export const bindings = shallowRef<Bound[]>([])
// The groups a sort would change: the others have no sort button.
export const unsorted = shallowRef<Target[]>([])
// The controls a restore would change, and those of them that are selected: without any, no restore button.
export const restorable = shallowRef<string[]>([])
export const selectedRestorable = computed(() => restoring(selection.value, restorable.value))
// The groups whose pin does not fit: their pin button is muted.
export const unpinnable = shallowRef<Target[]>([])

export function bind(message: Bindings): void {
  unpinnable.value = message.unpinnable
  bindings.value = message.bindings
  unsorted.value = message.unsorted
  restorable.value = message.restorable
}

// Shows the page `page`.
export function show(page: number): void {
  if (snapshot.value) turn(page - snapshot.value.page)
}

// An empty page after the page shown, which is then shown; the pages after it move one on.
export function addPage(): void {
  if (snapshot.value) act('add', { kind: 'page', name: String(snapshot.value.page) })
}

// Removes the page shown with its bindings; the pages after it move one back.
export function removePage(): void {
  if (snapshot.value) act('remove', { kind: 'page', name: String(snapshot.value.page) })
}
