// The pages of the map: the bindings of every page (for the overview) and the page intents.
import { shallowRef } from 'vue'
import type { Bindings, Bound, Target } from '../protocol'
import { act, snapshot, turn } from './map'

// The first binding of each control on every page, as the host last sent them.
export const bindings = shallowRef<Bound[]>([])
// The groups a sort would change: the others have no sort button.
export const unsorted = shallowRef<Target[]>([])

export function bind(message: Bindings): void {
  bindings.value = message.bindings
  unsorted.value = message.unsorted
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
